/**
 * Sherlock Desk Pet — Host half of the DeepSeek Harness plugin.
 *
 * The desktop pet itself is the bundled Windows/WPF program in bin/. This
 * plugin owns its lifecycle (start on enable, stop on disable), exposes a
 * same-origin HTTP control API for the Web UI, and registers the model-facing
 * `sherlock_pet` tool.
 */
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const BIN_DIR = path.join(HERE, 'bin')
const EXE = path.join(BIN_DIR, 'SherlockPet.exe')
const CMD_FILE = path.join(BIN_DIR, 'petcmd.txt')
const PLUGIN_INSTANCE_FILE = path.join(BIN_DIR, 'instance.txt')
const TEMP_INSTANCE_FILE = path.join(os.tmpdir(), 'SherlockDeskPet_instance.txt')
const SETTINGS_FILE = path.join(BIN_DIR, 'settings.ini')
const PLUGIN_VERSION = '3.4.0'
const ROUTE_BASE = '/sherlock-pet'

export const inject = ['tools', 'webServer']

const delay = ms => new Promise(resolve => setTimeout(resolve, ms))

/**
 * The pet writes %TEMP%\SherlockDeskPet_instance.txt when it loads:
 *   pid=<process id>
 *   exe=<absolute path of the running copy>
 * Every copy of the pet shares this single-instance registry, so the plugin
 * can tell its own managed process apart from a standalone copy, and can send
 * commands to whichever instance is actually running.
 */
function readInstance() {
  // The plugin passes PLUGIN_INSTANCE_FILE to the process it launches, and
  // every copy also writes the temp-directory entry.  Prefer a live entry.
  for (const file of [PLUGIN_INSTANCE_FILE, TEMP_INSTANCE_FILE]) {
    try {
      const info = {}
      for (const raw of fs.readFileSync(file, 'utf8').split(/\r?\n/)) {
        const i = raw.indexOf('=')
        if (i > 0) info[raw.slice(0, i).trim()] = raw.slice(i + 1).trim()
      }
      const pid = Number.parseInt(info.pid || '', 10)
      if (!Number.isInteger(pid) || pid <= 0 || !info.exe || !pidAlive(pid)) continue
      return { pid, exe: info.exe, exeDir: path.dirname(info.exe) }
    } catch { /* try the next candidate */ }
  }
  return null
}

function pidAlive(pid) {
  if (!pid) return false
  try { process.kill(pid, 0); return true }
  catch (err) { return err?.code === 'EPERM' }
}

function sameDir(a, b) {
  return path.resolve(a).toLowerCase() === path.resolve(b).toLowerCase()
}

function readSettings() {
  const out = {}
  try {
    for (const raw of fs.readFileSync(SETTINGS_FILE, 'utf8').split(/\r?\n/)) {
      const line = raw.trim()
      if (!line || line.startsWith('#')) continue
      const i = line.indexOf('=')
      if (i > 0) out[line.slice(0, i).trim()] = line.slice(i + 1).trim()
    }
  } catch { /* settings.ini may not exist yet */ }
  return out
}

function sendJson(res, status, value) {
  const body = JSON.stringify(value)
  try {
    res.writeHead(status, {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'Content-Length': Buffer.byteLength(body),
    })
    res.end(body)
  } catch { /* the browser may have navigated away */ }
}

function readJsonBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0
    const chunks = []
    req.on('data', chunk => {
      size += chunk.length
      if (size > 16384) {
        reject(new Error('请求体过大'))
        try { req.destroy() } catch {}
        return
      }
      chunks.push(chunk)
    })
    req.on('end', () => {
      try { resolve(chunks.length ? JSON.parse(Buffer.concat(chunks).toString('utf8')) : {}) }
      catch { reject(new Error('请求体不是有效的 JSON')) }
    })
    req.on('error', reject)
  })
}

export async function apply(ctx) {
  let child = null
  let ownsProcess = false
  let disposed = false
  let queue = Promise.resolve()
  let startError = ''

  const logWarn = (...parts) => {
    try { ctx.logger?.warn?.('sherlock-pet:', ...parts) } catch { /* logging is best effort */ }
  }

  function serialized(task) {
    const run = queue.then(task, task)
    queue = run.then(() => undefined, () => undefined)
    return run
  }

  function liveInstance() {
    const inst = readInstance()
    return inst && pidAlive(inst.pid) ? inst : null
  }

  /** Write one command atomically to the running instance, then wait until it is consumed. */
  async function writeCommand(command) {
    const inst = liveInstance()
    const target = inst ? path.join(inst.exeDir, 'petcmd.txt') : CMD_FILE
    const tmp = target + '.tmp'
    fs.writeFileSync(tmp, command, 'utf8')
    fs.renameSync(tmp, target)
    for (let i = 0; i < 50; i++) {
      await delay(70)
      if (!fs.existsSync(target)) return
    }
    throw new Error('桌宠没有响应控制命令（超时）')
  }

  async function isRunning() {
    return liveInstance() !== null
  }

  async function startPet() {
    const existing = liveInstance()
    if (existing) {
      // A live instance registered itself. Only one living in this plugin's
      // own bin/ belongs to us (e.g. a hot reload of the plugin); a standalone
      // copy in dist/ is a foreign instance and is never killed on dispose.
      ownsProcess = sameDir(existing.exeDir, BIN_DIR)
      startError = ''
      return { started: false, already: true }
    }
    if (!fs.existsSync(EXE)) throw new Error('找不到桌宠程序：' + EXE)
    if (disposed) throw new Error('插件正在卸载')
    const c = spawn(EXE, [], {
      cwd: BIN_DIR,
      windowsHide: true,
      stdio: 'ignore',
      env: Object.assign({}, process.env, { SHERLOCK_PET_INSTANCE_FILE: PLUGIN_INSTANCE_FILE }),
    })
    child = c
    c.once('exit', () => { if (child === c) child = null })
    c.once('error', err => logWarn('spawn failed', err))
    try { c.unref() } catch {}
    for (let i = 0; i < 55; i++) {
      await delay(100)
      const inst = liveInstance()
      if (inst) {
        ownsProcess = sameDir(inst.exeDir, BIN_DIR)
        startError = ''
        return { started: true, already: false }
      }
      if (c.exitCode !== null) break
    }
    throw new Error('桌宠启动失败（进程没有保持运行）')
  }

  async function stopPet() {
    const inst = liveInstance()
    if (!inst) return false
    try { await writeCommand('quit') } catch (e) { logWarn('quit command failed', e) }
    for (let i = 0; i < 40; i++) {
      await delay(100)
      if (!liveInstance()) { ownsProcess = false; child = null; return true }
    }
    // Last resort: terminate only the instance we identified, never by image name.
    try { process.kill(inst.pid) } catch {}
    ownsProcess = false
    child = null
    return true
  }

  async function ensureRunning() {
    if (!(await isRunning())) await startPet()
  }

  async function statusObject() {
    const running = await isRunning()
    const s = readSettings()
    const scaleRaw = Number(s.scale)
    return {
      ok: true,
      running,
      scale: Number.isFinite(scaleRaw) && scaleRaw >= 0.35 && scaleRaw <= 1.25 ? scaleRaw : 0.55,
      balance: s.balance_summary || '',
      topmost: s.topmost !== '0',
      chatter: s.chatter !== '0',
      startError,
      version: PLUGIN_VERSION,
    }
  }

  async function performActionInner(input) {
    const en = String(input?.locale || 'zh').toLowerCase().startsWith('en')
    const T = (zh, enText) => en ? enText : zh
    const action = String(input?.action || '').trim().toLowerCase()
    switch (action) {
      case 'status': {
        const st = await statusObject()
        const pct = Math.round(st.scale * 100)
        return {
          ok: true,
          message: st.running
            ? T(`夏洛克正在桌面上，大小 ${pct}%。` + (st.balance ? `上次余额：${st.balance}。` : ''),
                `Sherlock is on the desktop at ${pct}%.` + (st.balance ? ` Last balance: ${st.balance}.` : ''))
            : T('夏洛克现在不在桌面上（可以使用 show 召唤他）。', 'Sherlock is not on the desktop right now (use show to summon him).'),
        }
      }
      case 'show': {
        if (await isRunning()) return { ok: true, message: T('夏洛克已经在桌面上了。', 'Sherlock is already on the desktop.') }
        await startPet()
        return { ok: true, message: T('夏洛克已出现在桌面上。', 'Sherlock is now on the desktop.') }
      }
      case 'hide': {
        if (!(await isRunning())) return { ok: true, message: T('夏洛克本来就不在桌面上。', 'Sherlock is not on the desktop.') }
        await stopPet()
        return { ok: true, message: T('已把夏洛克收起来（插件仍在，随时可以再召唤）。', 'Sherlock has been put away (the plugin stays; summon him any time).') }
      }
      case 'say': {
        const text = String(input?.text || '').trim()
        if (!text) return { ok: false, message: T('say 需要 text 参数。', 'say needs a text parameter.') }
        if (text.length > 400) return { ok: false, message: T('text 最长 400 个字符。', 'text must be at most 400 characters.') }
        await ensureRunning()
        await writeCommand('echo:' + text.replace(/\r?\n/g, ' '))
        const snippet = text.length > 42 ? text.slice(0, 42) + '…' : text
        return { ok: true, message: T('已让夏洛克说：' + snippet, 'Asked Sherlock to say: ' + snippet) }
      }
      case 'deduce': {
        await ensureRunning()
        await writeCommand('double')
        return { ok: true, message: T('夏洛克开始了推理表演。', 'Sherlock starts a deduction.') }
      }
      case 'click': {
        await ensureRunning()
        await writeCommand('click')
        return { ok: true, message: T('夏洛克回了一句闲话。', 'Sherlock quips back.') }
      }
      case 'sleep': {
        await ensureRunning()
        await writeCommand('sleep')
        return { ok: true, message: T('夏洛克闭目养神去了。', 'Sherlock takes a nap.') }
      }
      case 'wake': {
        await ensureRunning()
        await writeCommand('wake')
        return { ok: true, message: T('夏洛克被叫醒了。', 'Sherlock is awake.') }
      }
      case 'walk': {
        await ensureRunning()
        await writeCommand('walk')
        return { ok: true, message: T('夏洛克出去散步巡逻了（约 8.5 秒）。', 'Sherlock sets off on patrol (about 8.5 seconds).') }
      }
      case 'stopwalk': {
        await ensureRunning()
        await writeCommand('stopwalk')
        return { ok: true, message: T('夏洛克停下了脚步。', 'Sherlock stops walking.') }
      }
      case 'balance': {
        await ensureRunning()
        const before = readSettings().balance_summary || ''
        await writeCommand('balance')
        let after = before
        for (let i = 0; i < 60; i++) {
          await delay(150)
          after = readSettings().balance_summary || ''
          if (after && after !== before) break
        }
        return {
          ok: true,
          message: after && after !== before
            ? T(`查到了：充值余额 ${after}（赠送余额与明细见夏洛克的气泡）。`,
                `Balance found: top-up ${after} (bonus and details are in Sherlock's bubble).`)
            : T('已发起余额查询，结果会显示在夏洛克的对话气泡里。', 'Balance query sent; the result will appear in Sherlock\'s speech bubble.'),
        }
      }
      case 'size': {
        const scale = Number(input?.scale)
        if (!Number.isFinite(scale)) return { ok: false, message: T('size 需要 0.35–1.25 之间的 scale 数字。', 'size needs a scale number between 0.35 and 1.25.') }
        const clamped = Math.min(1.25, Math.max(0.35, scale))
        const rounded = Math.round(clamped * 100) / 100
        await ensureRunning()
        await writeCommand('size:' + rounded.toFixed(2))
        return { ok: true, message: T(`大小已调整为 ${Math.round(rounded * 100)}%。`, `Size set to ${Math.round(rounded * 100)}%.`) }
      }
      case 'home': {
        await ensureRunning()
        await writeCommand('home')
        return { ok: true, message: T('夏洛克已回到屏幕右下角。', 'Sherlock is back at the bottom-right corner.') }
      }
      default:
        return { ok: false, message: T(`未知动作：${action || '(空)'}`, `Unknown action: ${action || '(empty)'}`) }
    }
  }

  function performAction(input) {
    const en = String(input?.locale || '').toLowerCase().startsWith('en')
    return serialized(async () => {
      try {
        return await performActionInner(input)
      } catch (err) {
        return { ok: false, message: (en ? 'Action failed: ' : '操作失败：') + (err?.message || String(err)) }
      }
    })
  }

  // ----- HTTP API for the Web UI (authenticated by the DSH Web server) -----
  const route = {
    kind: 'prefix',
    path: ROUTE_BASE,
    auth: 'required',
    async handler(req, res) {
      const url = new URL(req.url || '/', 'http://sherlock-pet.invalid')
      const p = url.pathname
      if (p === ROUTE_BASE + '/status') {
        if (req.method !== 'GET') return sendJson(res, 405, { ok: false, message: 'Method not allowed' })
        try { return sendJson(res, 200, await statusObject()) }
        catch (err) { return sendJson(res, 500, { ok: false, message: '状态读取失败：' + (err?.message || String(err)) }) }
      }
      if (p === ROUTE_BASE + '/action') {
        if (req.method !== 'POST') return sendJson(res, 405, { ok: false, message: 'Method not allowed' })
        let payload
        try { payload = await readJsonBody(req) }
        catch (err) { return sendJson(res, 400, { ok: false, message: err?.message || '无效请求' }) }
        const result = await performAction(payload)
        const st = await statusObject().catch(() => ({}))
        return sendJson(res, 200, Object.assign({}, result, st, { message: result.message }))
      }
      return sendJson(res, 404, { ok: false, message: 'Not found' })
    },
  }

  // ----- Model-facing tool --------------------------------------------------
  const tool = {
    name: 'sherlock_pet',
    description: '控制 DeepSeek Harness 的夏洛克桌宠：查看/召唤/收起桌面上的夏洛克，让他说话、表演推理、散步或小憩，调整他的大小，以及让他查询 Harness 余额。仅在用户想与桌宠互动或明确请求这些操作时调用。',
    parameters: {
      type: 'object',
      properties: {
        action: {
          type: 'string',
          enum: ['status', 'show', 'hide', 'say', 'click', 'deduce', 'sleep', 'wake', 'walk', 'stopwalk', 'balance', 'size', 'home'],
          description: '要执行的动作。status=查看状态；show/hide=显示或收起桌宠；say=让桌宠说 text；click=随机说一句；deduce=推理表演；sleep/wake=小憩或叫醒；walk/stopwalk=散步或停下；balance=查询 Harness 余额；size=调整大小；home=回到右下角。',
        },
        text: { type: 'string', description: '仅 action=say 时使用：让桌宠说的话（最多 400 个字符）。' },
        scale: { type: 'number', description: '仅 action=size 时使用：0.35–1.25 之间的缩放比例（0.55 为默认大小）。' },
      },
      required: ['action'],
      additionalProperties: false,
    },
    output: {
      schema: {
        type: 'object',
        properties: {
          ok: { type: 'boolean' },
          message: { type: 'string' },
        },
        required: ['ok', 'message'],
        additionalProperties: false,
      },
      render: (_args, value) => [{ type: 'text', text: value?.message || (value?.ok ? 'ok' : 'failed') }],
    },
    async execute(args) {
      const result = await performAction(args && typeof args === 'object' ? args : {})
      return { ok: result.ok === true, message: String(result.message || '') }
    },
  }

  // ----- Plugin lifecycle ----------------------------------------------------
  const offRoute = ctx.webServer.register(route)
  const offTool = ctx.tools.register(tool)

  ctx.effect(() => {
    return () => {
      disposed = true
      try { offRoute() } catch {}
      try { offTool() } catch {}
      if (ownsProcess) {
        // Quit gracefully through the running instance's command file; after a
        // grace period kill only that PID (never every SherlockPet.exe).
        const inst = liveInstance()
        const pid = inst?.pid
        try { fs.writeFileSync(inst ? path.join(inst.exeDir, 'petcmd.txt') : CMD_FILE, 'quit', 'utf8') } catch {}
        const c = child
        const timer = setTimeout(() => {
          try { if (pid && liveInstance()?.pid === pid) process.kill(pid) } catch {}
          try { if (c && c.exitCode === null) c.kill() } catch {}
        }, 1500)
        timer.unref?.()
        ownsProcess = false
      }
    }
  })

  // Auto-start on enable. Existing instances are adopted as "already running".
  try {
    await startPet()
    ctx.logger?.info?.('sherlock-pet: 桌面夏洛克已就绪')
  } catch (err) {
    startError = err?.message || String(err)
    logWarn('auto start failed', err)
  }
}
