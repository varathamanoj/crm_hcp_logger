import type { ReactNode } from "react";

interface FormFieldProps {
  label: string;
  highlighted: boolean;
  children: ReactNode;
  className?: string;
}


export default function FormField({ label, highlighted, children, className = "" }: FormFieldProps) {
  return (
    <div className={className}>
      <label className="mb-1.5 block text-[13px] font-medium text-muted">{label}</label>
      <div
        key={highlighted ? `${label}-${Date.now()}` : label}
        className={`rounded-md border border-line bg-canvas/60 px-3 py-2.5 text-[14px] text-ink min-h-[42px] ${
          highlighted ? "animate-fieldSync" : ""
        }`}
      >
        {children}
      </div>
    </div>
  );
}
