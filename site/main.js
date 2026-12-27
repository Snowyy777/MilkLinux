const root = document.documentElement;
const toggle = document.querySelector('#theme');
const copy = document.querySelector('#copy');
root.classList.toggle('dark', matchMedia('(prefers-color-scheme: dark)').matches);
toggle.onclick = () => root.classList.toggle('dark');
copy.onclick = async () => {
  const code = document.querySelector('code');
  try {
    await navigator.clipboard.writeText(code.textContent);
    copy.textContent = copy.dataset.done;
  } catch {
    const range = document.createRange();
    range.selectNodeContents(code);
    getSelection().removeAllRanges();
    getSelection().addRange(range);
  }
};
