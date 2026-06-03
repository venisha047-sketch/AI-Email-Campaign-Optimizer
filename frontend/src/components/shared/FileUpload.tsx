import { ChangeEvent, DragEvent, useRef, useState } from "react";

const FileUpload = ({
  onFileSelect,
  disabled
}: {
  onFileSelect: (file: File) => void;
  disabled?: boolean;
}) => {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
    const file = event.dataTransfer.files?.[0];
    if (file) {
      onFileSelect(file);
    }
  };

  const handleChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      onFileSelect(file);
    }
  };

  return (
    <div
      className={`rounded-3xl border-2 border-dashed p-10 text-center transition ${
        isDragging ? "border-brand-primary bg-indigo-50" : "border-brand-border bg-white/80"
      }`}
      onDragEnter={(event) => {
        event.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={(event) => {
        event.preventDefault();
        setIsDragging(false);
      }}
      onDragOver={(event) => event.preventDefault()}
      onDrop={handleDrop}
    >
      <p className="text-lg font-semibold text-brand-text">Drag and drop your CSV file</p>
      <p className="mt-2 text-sm text-brand-muted">or click below to browse</p>
      <button
        className="btn-primary mt-6"
        disabled={disabled}
        onClick={() => inputRef.current?.click()}
        type="button"
      >
        Choose File
      </button>
      <input
        ref={inputRef}
        accept=".csv"
        className="hidden"
        onChange={handleChange}
        type="file"
      />
    </div>
  );
};

export default FileUpload;

