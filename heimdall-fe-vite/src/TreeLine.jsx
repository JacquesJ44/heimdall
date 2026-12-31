// Vertical line linking child rows to their parent. The containing cell must be `relative`.
const TreeLine = ({ className }) => (
    <span aria-hidden="true" className={`absolute inset-y-0 w-0.5 bg-accent ${className}`} />
);

export default TreeLine;
