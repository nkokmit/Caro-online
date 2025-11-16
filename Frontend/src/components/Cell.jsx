
export default function Cell({ value, onClick, disabled }) {
  const classNames = `cell ${value==='X'?'cell-x':value==='O'?'cell-o':''}`;

  return (
    <button
      className={classNames}
      disabled={disabled || !!value}
      onClick={onClick}
    >
      {value}
    </button>
  );
}