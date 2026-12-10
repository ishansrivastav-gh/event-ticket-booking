import { useState } from "react";
import Modal from "./Modal";

interface ConfirmDialogProps {
  title: string;
  message: string;
  confirmLabel: string;
  onConfirm: () => Promise<void>;
  onClose: () => void;
}

export default function ConfirmDialog({ title, message, confirmLabel, onConfirm, onClose }: ConfirmDialogProps) {
  const [busy, setBusy] = useState(false);
  const run = async () => {
    setBusy(true);
    try {
      await onConfirm();
    } finally {
      setBusy(false);
    }
  };
  return (
    <Modal title={title} onClose={onClose}>
      <p className="text-ink-soft">{message}</p>
      <div className="mt-6 flex justify-end gap-3">
        <button type="button" onClick={onClose} className="rounded-xl px-4 py-2.5 font-semibold hover:bg-page">Keep it</button>
        <button type="button" onClick={run} disabled={busy} className="rounded-xl bg-danger px-4 py-2.5 font-bold text-white disabled:opacity-60">
          {busy ? "Working…" : confirmLabel}
        </button>
      </div>
    </Modal>
  );
}
