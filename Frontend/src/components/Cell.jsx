export default function Cell({ value, onClick, disabled }) {
  return (
    <button
      className={`cell ${value==='X'?'cell-x':value==='O'?'cell-o':''}`}
      disabled={disabled || !!value}
      onClick={onClick}
    >
      {value}
    </button>
  );
}
