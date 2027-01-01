/* Animated walks and the next-letter box. No libraries, and nothing is loaded from other sites.
   A walk is a numbered list inside <div class="walk" markdown>. Without this script it stays a list. */
(() => {
  const here = document.currentScript.src
  const files = {}
  const load = name => files[name] ??= fetch(new URL(`../data/${name}.json`, here)).then(reply => {
    if (!reply.ok) throw new Error(`${name}: ${reply.status}`)
    return reply.json()
  })

  const make = (tag, name, text) => {
    const node = document.createElement(tag)
    if (name) node.className = name
    if (text !== undefined) node.textContent = text
    return node
  }
  const button = (text, run, name = "walk__button") => {
    const node = make("button", name, text)
    node.type = "button"
    node.addEventListener("click", run)
    return node
  }
  const show = letter => ({ " ": "space", "\n": "new line" })[letter] ?? letter

  /* The text so far, with the letters that the model looks at and the newest ones marked */
  function paintText(box, { text, look = 0, new: fresh = 0 }) {
    const marks = [...text].map((letter, i) => {
      const left = text.length - i
      return [letter === "\n" ? "↵\n" : letter, (left <= look ? "look " : "") + (left <= fresh ? "fresh" : "")]
    })
    box.replaceChildren(...marks.map(([letter, name]) => make("span", name.trim(), letter)))
  }

  function paintBars(box, bars = [], picked) {
    bars.forEach(([letter, share], i) => {
      const row = box.children[i] ?? box.appendChild(make("div", "bars__row"))
      if (!row.firstChild) {
        row.append(make("span", "bars__label"), make("span", "bars__track"), make("span", "bars__share"))
        row.children[1].append(make("span", "bars__fill"))
      }
      row.classList.toggle("is-picked", letter === picked)
      row.children[0].textContent = show(letter)
      row.children[1].firstChild.style.width = `${share}%`
      row.children[2].textContent = `${share}%`
    })
    ;[...box.children].forEach((row, i) => {
      const off = i >= bars.length
      row.classList.toggle("is-off", off)
      if (!off) return
      row.children[0].textContent = row.children[2].textContent = ""
      row.children[1].firstChild.style.width = "0"
    })
  }

  const scenes = {
    /* One box for each step, made from the words in bold; the small print comes from the words in italics */
    flow(stage, items, walk, go) {
      const boxes = items.map((item, i) => {
        const box = button("", () => go(i), "flow__box")
        box.append(make("span", "flow__name", item.querySelector("strong")?.textContent ?? `Step ${i + 1}`))
        const small = item.querySelector("em")
        if (small) box.append(make("span", "flow__small", small.textContent))
        return box
      })
      stage.append(...boxes)
      if (walk.dataset.repeat) stage.append(make("p", "flow__repeat", walk.dataset.repeat))
      return step => boxes.forEach((box, i) => {
        box.classList.toggle("is-now", i === step)
        box.classList.toggle("is-done", i < step)
        box.setAttribute("aria-current", i === step ? "step" : "false")
      })
    },
    /* Text and bars with real numbers from docs/data/walks.json */
    async letters(stage, items, walk) {
      const frames = (await load("walks"))[walk.dataset.frames]
      if (frames?.length !== items.length) throw new Error("the steps and the frames don't match")
      const text = make("p", "letters__text"), facts = make("p", "letters__facts"), bars = make("div", "bars")
      stage.append(text, facts, bars)
      paintBars(bars, frames.findLast(frame => frame.bars).bars) // so that the height never changes
      return step => {
        const frame = frames[step]
        paintText(text, frame)
        facts.hidden = frame.loss === undefined
        facts.textContent = facts.hidden ? "" :
          `Rounds of training: ${frame.step.toLocaleString("en")}. Loss on new text: ${frame.loss.toFixed(2)}`
        paintBars(bars, frame.bars, frame.pick)
      }
    }
  }

  async function startWalk(walk) {
    const list = walk.querySelector("ol"), items = [...list.children]
    const stage = make("div", `walk__stage ${walk.dataset.scene ?? "flow"}`)
    const count = make("span", "walk__count"), bar = make("div", "walk__bar")
    let now = 0, timer
    const go = (step, keep) => {
      if (!keep) stop()
      now = step
      draw(step)
      items.forEach((item, i) => item.classList.toggle("is-now", i === step))
      count.textContent = `${step + 1} of ${items.length}`
      back.disabled = step === 0
      next.disabled = step === items.length - 1
    }
    const stop = () => { clearTimeout(timer); timer = undefined; play.textContent = "Play" }
    // long enough to read the step at an easy pace
    const wait = () => Math.max(3500, items[now].textContent.trim().split(/\s+/).length * 330)
    const tick = () => { timer = setTimeout(() => {
      if (!walk.isConnected || now === items.length - 1) return stop()
      go(now + 1, true)
      tick()
    }, wait()) }
    const back = button("Back", () => go(now - 1)), next = button("Next", () => go(now + 1), "walk__button walk__next")
    const play = button("Play", () => {
      if (timer) return stop()
      if (now === items.length - 1) go(0)
      play.textContent = "Pause"
      tick()
    })
    const all = button("Show as a list", () => {
      stop()
      all.textContent = walk.classList.toggle("is-list") ? "Show as steps" : "Show as a list"
    }, "walk__all")
    const draw = await (scenes[walk.dataset.scene ?? "flow"])(stage, items, walk, go)
    bar.append(back, next, play, count, all)
    walk.prepend(stage)
    walk.append(bar)
    list.setAttribute("aria-live", "polite")
    walk.classList.add("is-on")
    go(0)
  }

  async function startBox(box) {
    const table = await load("next-letter")
    const field = make("textarea"), label = make("label", "", "Type a few letters"), bars = make("div", "bars")
    const note = make("p", "try__note"), bar = make("div", "walk__bar")
    const first = box.dataset.start ?? "The king"
    field.rows = 4
    field.maxLength = 600
    field.spellcheck = false
    label.append(field)
    const guess = () => {
      const flat = table[field.value.slice(-3)] ?? []
      return Array.from({ length: flat.length / 2 }, (_, i) => [flat[2 * i], flat[2 * i + 1]])
    }
    const paint = () => {
      const best = guess(), last = [...field.value.slice(-3)].map(show).join(" · ")
      paintBars(bars, best)
      note.textContent = field.value.length < 3 ? "It needs at least three letters." : best.length
        ? `It looks only at: ${last}`
        : `It looks only at: ${last}. It saw that fewer than five times, so it has nothing to go on.`
      one.disabled = many.disabled = !best.length || field.value.length >= field.maxLength
    }
    const write = times => {
      for (let i = 0; i < times && field.value.length < field.maxLength; i++) {
        const best = guess()
        if (!best.length) break
        let left = Math.random() * best.reduce((sum, [, share]) => sum + share, 0)
        field.value += (best.find(([, share]) => (left -= share) < 0) ?? best[0])[0]
      }
      paint()
      field.scrollTop = field.scrollHeight
    }
    const one = button("Write one letter", () => write(1), "walk__button walk__next")
    const many = button("Write 50", () => write(50))
    const again = button("Start again", () => { field.value = first; paint() }, "walk__all")
    field.value = first
    field.addEventListener("input", paint)
    bar.append(one, many, again)
    box.replaceChildren(label, bar, note, bars)
    box.classList.add("is-on")
    paint()
  }

  const start = () => {
    document.querySelectorAll(".walk").forEach(walk => startWalk(walk).catch(console.error))
    document.querySelectorAll(".next-letter").forEach(box => startBox(box).catch(console.error))
  }
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", start) : start()
})()
