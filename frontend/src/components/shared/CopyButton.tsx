import { Copy } from "lucide-react";
import toast from "react-hot-toast";

const CopyButton = ({ value, label = "Copy" }: { value: string; label?: string }) => {
  const handleCopy = async () => {
    await navigator.clipboard.writeText(value);
    toast.success("Copied to clipboard");
  };

  return (
    <button className="btn-secondary gap-2 px-3 py-2 text-sm" onClick={handleCopy} type="button">
      <Copy size={16} />
      {label}
    </button>
  );
};

export default CopyButton;

