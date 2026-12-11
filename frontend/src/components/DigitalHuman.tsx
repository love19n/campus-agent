interface DigitalHumanProps {
  status: "idle" | "thinking" | "speaking";
}

const LABELS = {
  idle: "在线",
  thinking: "思考中",
  speaking: "回答中",
};

export default function DigitalHuman({ status }: DigitalHumanProps) {
  return (
    <div className="digital-human">
      <div className={`avatar avatar-${status}`}>
        <span className="avatar-face">◕‿◕</span>
      </div>
      <div className="digital-human-meta">
        <strong>校园小助手</strong>
        <span className={`dot dot-${status}`} />
        <span>{LABELS[status]}</span>
      </div>
    </div>
  );
}
