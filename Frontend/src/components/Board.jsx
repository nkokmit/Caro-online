import Cell from "./Cell";

export default function Board({ board, onCellClick, disabled }) {
  const n = board?.length || 15;
  return (
    <div className="board" style={{ gridTemplateColumns: `repeat(${n}, var(--cell))` }}>
      {board.map((row, r) => row.map((v, c) => (
        <Cell 
          key={`${r}-${c}`} 
          value={v} 
          onClick={() => onCellClick(r,c)} 
          disabled={disabled}
        />
      )))}
    </div>
  );
}