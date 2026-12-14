// Each diagram belongs to one source question and has its own state on the page.
class KafkaOffsetDiagram extends HTMLElement {
  connectedCallback() {
    if (this.firstElementChild) return;
    this.innerHTML = `
      <figure class="java-diagram">
        <figcaption>Where will the consumer restart?</figcaption>
        <p>One partition returns three notifications. Follow the workers, then choose which offset the group records.</p>
        <ol class="diagram-track" aria-label="Notifications in partition order">
          ${[40, 41, 42].map(n => '<li><strong>Offset ' + n + '</strong><span>Polled</span></li>').join('')}
        </ol>
        <label class="diagram-choice" hidden>Offset to commit
          <select><option value="41">41 · First unfinished record</option><option value="43">43 · End of polled batch</option></select>
        </label>
        <p class="diagram-caption" role="status"></p>
        <div class="actions"><button type="button" class="btn" data-back>Previous</button>
          <button type="button" class="btn primary" data-next>Run workers</button></div>
      </figure>`;
    let step = 0;
    const choice = this.querySelector('select');
    const back = this.querySelector('[data-back]');
    const next = this.querySelector('[data-next]');
    const draw = () => {
      const skipsWork = choice.value === '43';
      const records = step === 0 ? ['Polled', 'Polled', 'Polled']
        : step < 3 ? ['Finished', 'Pending', 'Finished']
        : skipsWork ? ['Finished', 'Skipped', 'Finished'] : ['Finished', 'Read next', 'Will replay'];
      this.querySelectorAll('li').forEach((cell, index) => {
        cell.querySelector('span').textContent = records[index];
        cell.dataset.state = records[index];
      });
      choice.parentElement.hidden = step !== 1;
      const captions = [
        'Poll returned offsets 40 through 42. The next consumer position is 43. The workers still have all three notifications to send.',
        'Workers finished 40 and 42. Worker 41 is still pending. Pick a commit position and predict what happens if the process stops.',
        'The broker acknowledged offset ' + choice.value + '. The process now crashes with notification 41 still in memory.',
        skipsWork ? 'The replacement starts at 43. Notification 41 was never sent and this group skips it on restart.'
          : 'The replacement starts at 41 and can finish the pending notification. It will also see 42 again, so use its event ID to prevent a second send.'
      ];
      this.querySelector('[role=status]').textContent = captions[step];
      back.disabled = step === 0;
      next.textContent = ['Run workers', 'Commit offset', 'Restart consumer', 'Try again'][step];
    };
    next.onclick = () => { step = (step + 1) % 4; draw(); };
    back.onclick = () => { step--; draw(); if (back.disabled) next.focus(); };
    draw();
  }
}

class JavaHashSetDiagram extends HTMLElement {
  connectedCallback() {
    if (this.firstElementChild) return;
    this.innerHTML = `
      <figure class="java-diagram">
        <figcaption>Will HashSet keep the second key?</figcaption>
        <p>A <code>HashSet&lt;String&gt;</code> already contains <code>"FB"</code>. Choose a second String to add to that starting set.</p>
        <label class="diagram-choice">Second key
          <select><option value="FB">A new String("FB")</option><option value="Ea">A new String("Ea")</option></select>
        </label>
        <ol class="diagram-track" aria-label="HashSet insertion">
          <li><strong>Hash code</strong><span>2236 for both</span></li>
          <li><strong>equals()</strong><span data-equality></span></li>
          <li><strong>Set size</strong><span data-size></span></li>
        </ol>
        <p class="diagram-caption" role="status"></p>
      </figure>`;
    const choice = this.querySelector('select');
    const draw = () => {
      const equal = choice.value === 'FB';
      this.querySelector('[data-equality]').textContent = String(equal);
      this.querySelector('[data-size]').textContent = equal ? '1 key' : '2 keys';
      this.querySelector('[role=status]').textContent = equal
        ? 'The two String objects contain the same characters. add() returns false and the existing key stays in the set.'
        : '“Ea” and “FB” share a hash code, but their characters differ. add() returns true and the set keeps both keys.';
    };
    choice.onchange = draw;
    draw();
  }
}

customElements.define('kafka-offset-diagram', KafkaOffsetDiagram);
customElements.define('java-hashset-diagram', JavaHashSetDiagram);
