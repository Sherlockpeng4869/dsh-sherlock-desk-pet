window.__ModuleLoader__.load({
  id: 'dsh-sherlock-desk-pet',
  factory(require) {
    const React = require('react')
    const h = React.createElement
    const NS = 'sherlockPet'
    const API = '/sherlock-pet'

    const zh = {
      name: '夏洛克桌宠',
      running: '运行中',
      stopped: '已收起',
      connecting: '连接中…',
      offline: '暂时连不上桌宠接口',
      deduce: '推理',
      balance: '余额',
      size: '大小',
      sizeHint: '点击切换到下一档大小',
      hide: '收起',
      show: '召唤',
      busy: '处理中…',
      failed: '操作失败',
      startFailed: '启动失败，点「召唤」重试',
      httpError: '请求失败',
    }
    const en = {
      name: 'Sherlock desk pet',
      running: 'Running',
      stopped: 'Hidden',
      connecting: 'Connecting…',
      offline: 'Pet endpoint is unreachable',
      deduce: 'Deduce',
      balance: 'Balance',
      size: 'Size',
      sizeHint: 'Click to switch to the next size',
      hide: 'Hide',
      show: 'Summon',
      busy: 'Working…',
      failed: 'Action failed',
      startFailed: 'Could not start — click Summon to retry',
      httpError: 'Request failed',
    }

    const CSS = [
      '.sp-pet-dock{display:flex;align-items:center;gap:8px;flex-wrap:wrap;flex:1 0 100%;width:100%;box-sizing:border-box;min-height:28px;padding:2px 2px 0;font-size:12px;line-height:18px;color:var(--dsw-alias-label-secondary)}',
      '.sp-pet-brand{display:inline-flex;align-items:center;gap:6px;font-weight:600;color:var(--dsw-alias-label-primary)}',
      '.sp-pet-state{display:inline-flex;align-items:center;gap:6px;min-width:0;max-width:min(100%,360px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '.sp-pet-state--error{color:var(--dsw-alias-state-error-primary)}',
      '.sp-pet-dot{width:7px;height:7px;border-radius:50%;background:var(--dsw-alias-state-idle-primary);flex:0 0 auto}',
      '.sp-pet-dot--on{background:var(--dsw-alias-state-success-primary)}',
      '.sp-pet-spacer{flex:1 1 8px}',
      '.sp-pet-btn{appearance:none;border:1px solid var(--dsw-alias-border-l1);background:transparent;color:var(--dsw-alias-label-primary);border-radius:999px;padding:3px 11px;font:inherit;font-size:12px;line-height:18px;cursor:pointer;white-space:nowrap}',
      '.sp-pet-btn:hover:not([aria-disabled="true"]){border-color:var(--dsw-alias-border-l2);background:var(--dsw-alias-bg-layer-1)}',
      '.sp-pet-btn:focus-visible{outline:2px solid var(--dsw-alias-brand-primary);outline-offset:1px}',
      '.sp-pet-btn[aria-disabled="true"]{opacity:.55;cursor:default}',
    ].join('\n')

    const SIZES = [0.45, 0.55, 0.70, 0.85, 1.00]

    function DeerstalkerGlyph() {
      return h('svg', {
        viewBox: '0 0 36 36', width: 20, height: 20, 'aria-hidden': true,
        style: { display: 'block', flex: '0 0 auto' },
      },
        h('path', { d: 'M5 17C5 10.5 10.5 6 18 5C25.5 6 31 10.5 31 17C26 19.5 10 19.5 5 17Z', fill: '#8a7350' }),
        h('path', { d: 'M4.5 16.2C10.5 19 25.5 19 31.5 16.2C31 20 27.5 22.5 22.7 23.4C20.5 23.8 15.5 23.8 13.3 23.4C8.5 22.5 5 20 4.5 16.2Z', fill: '#6b573d' }),
        h('path', { d: 'M8 16C7 12 9.5 8.8 13 7C13.5 9 12.3 11 10.7 12.5C9.7 13.5 8.8 14.7 8 16Z', fill: '#9b825b' }),
        h('path', { d: 'M28 16C29 12 26.5 8.8 23 7C22.5 9 23.7 11 25.3 12.5C26.3 13.5 27.2 14.7 28 16Z', fill: '#9b825b' }),
        h('path', { d: 'M18 9.4C15.7 7.8 13.7 7.3 13.1 8.4C12.6 9.5 15.2 10.4 18 10.1C20.8 10.4 23.4 9.5 22.9 8.4C22.3 7.3 20.3 7.8 18 9.4Z', fill: '#a18a61' }),
        h('circle', { cx: 18, cy: 9.5, r: 1.4, fill: '#5d4a32' }),
        h('circle', { cx: 26.5, cy: 26.5, r: 5.4, fill: 'none', stroke: '#c79a4a', strokeWidth: 2.6 }),
        h('path', { d: 'M22.5 30.5L17.5 34', stroke: '#c79a4a', strokeWidth: 2.8, strokeLinecap: 'round' }),
        h('circle', { cx: 26.5, cy: 26.5, r: 5.4, fill: 'none', stroke: 'var(--dsw-alias-label-primary, #2a211b)', strokeWidth: 0.9, opacity: 0.45 })
      )
    }

    function makeDock(ctx) {
      const t = ctx.locale.bind(NS)
      const currentLocale = () => {
        try { return ctx.locale.getLocale().active === 'en' ? 'en' : 'zh' }
        catch { return 'zh' }
      }

      return function SherlockPetDock(props) {
        const [status, setStatus] = React.useState(null)
        const [loadError, setLoadError] = React.useState('')
        const [actionError, setActionError] = React.useState('')
        const [busy, setBusy] = React.useState(false)
        const [notice, setNotice] = React.useState('')

        React.useEffect(() => {
          let alive = true
          const load = async () => {
            try {
              const res = await fetch(API + '/status', { credentials: 'same-origin', headers: { accept: 'application/json' } })
              if (!res.ok) throw new Error('HTTP ' + res.status)
              const data = await res.json()
              if (!alive) return
              setStatus(data)
              setLoadError('')
            } catch (e) {
              if (!alive) return
              setLoadError(t('offline'))
            }
          }
          load()
          const timer = setInterval(load, 4000)
          return () => { alive = false; clearInterval(timer) }
        }, [])

        React.useEffect(() => {
          if (!notice) return
          const timer = setTimeout(() => setNotice(''), 3600)
          return () => clearTimeout(timer)
        }, [notice])

        const act = async (payload) => {
          if (busy) return
          setBusy(true)
          try {
            let res
            try {
              res = await fetch(API + '/action', {
                method: 'POST',
                credentials: 'same-origin',
                headers: { 'content-type': 'application/json' },
                body: JSON.stringify(Object.assign({ locale: currentLocale() }, payload)),
              })
            } catch (e) {
              setActionError(t('offline'))
              setNotice('')
              return
            }
            const data = await res.json().catch(() => ({}))
            if (typeof data.running === 'boolean') setStatus(data)
            if (!res.ok) {
              setActionError(data.message || (t('httpError') + ' (' + res.status + ')'))
              setNotice('')
              return
            }
            setLoadError('')
            if (data.ok === false) {
              setActionError(data.message || t('failed'))
              setNotice('')
              return
            }
            setActionError('')
            if (data.message) setNotice(data.message)
          } catch (e) {
            setActionError(t('failed'))
            setNotice('')
          } finally {
            setBusy(false)
          }
        }

        const s = status
        const running = !!s && s.running === true
        const pct = Math.round(((s && typeof s.scale === 'number' ? s.scale : 0.55)) * 100)
        const errorText = actionError || loadError
        const stateText = busy
          ? t('busy')
          : errorText || notice || (s === null ? t('connecting') : running ? t('running') : s.startError ? t('startFailed') : t('stopped'))

        const buttons = []
        if (s !== null) {
          if (running) {
            buttons.push(h('button', { key: 'deduce', type: 'button', className: 'sp-pet-btn', 'aria-disabled': busy ? 'true' : undefined, onClick: () => act({ action: 'deduce' }) }, t('deduce')))
            buttons.push(h('button', { key: 'balance', type: 'button', className: 'sp-pet-btn', 'aria-disabled': busy ? 'true' : undefined, onClick: () => act({ action: 'balance' }) }, t('balance')))
            const nextSize = SIZES.find(x => x > (s.scale || 0) + 0.005) || SIZES[0]
            const sizeLabel = t('size') + ' ' + pct + '%'
            const sizeDescription = sizeLabel + ' — ' + t('sizeHint') + ' → ' + Math.round(nextSize * 100) + '%'
            buttons.push(h('button', {
              key: 'size', type: 'button', className: 'sp-pet-btn', 'aria-disabled': busy ? 'true' : undefined,
              'aria-label': sizeDescription,
              title: sizeDescription,
              onClick: () => act({ action: 'size', scale: nextSize }),
            }, sizeLabel))
            buttons.push(h('button', { key: 'hide', type: 'button', className: 'sp-pet-btn', 'aria-disabled': busy ? 'true' : undefined, onClick: () => act({ action: 'hide' }) }, t('hide')))
          } else {
            buttons.push(h('button', { key: 'show', type: 'button', className: 'sp-pet-btn', 'aria-disabled': busy ? 'true' : undefined, onClick: () => act({ action: 'show' }) }, t('show')))
          }
        }

        return h(React.Fragment, null,
          h('style', null, CSS),
          h('div', { className: 'sp-pet-dock', role: 'group', 'aria-label': t('name'), 'aria-busy': busy ? 'true' : undefined, 'data-sherlock-pet-dock': '' },
            h('span', { className: 'sp-pet-brand' }, h(DeerstalkerGlyph), h('span', null, t('name'))),
            h('span', {
              className: 'sp-pet-state' + (errorText && !busy ? ' sp-pet-state--error' : ''),
              role: 'status', 'aria-live': 'polite', title: stateText,
            },
              h('span', { className: 'sp-pet-dot' + (running ? ' sp-pet-dot--on' : ''), 'aria-hidden': true }),
              h('span', null, stateText)
            ),
            h('span', { className: 'sp-pet-spacer' }),
            buttons
          )
        )
      }
    }

    return {
      inject: ['slots', 'locale'],
      apply(ctx) {
        ctx.effect(() => ctx.locale.register(NS, { zh, en }), 'sherlock-pet: dictionaries')
        ctx.slots.inject('conversation.composer.dock', () => ctx.slots.register({
          name: 'conversation.composer.dock',
          id: 'sherlock-pet-dock',
          order: 50,
          locale: NS,
        }, makeDock(ctx)))
      },
    }
  },
})
