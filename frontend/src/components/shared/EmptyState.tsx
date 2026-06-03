import { ReactNode } from "react";

const EmptyState = ({
  title,
  description,
  action
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) => (
  <div className="card-surface p-10 text-center">
    <h3 className="text-xl font-semibold text-brand-text">{title}</h3>
    <p className="mx-auto mt-2 max-w-lg text-sm text-brand-muted">{description}</p>
    {action ? <div className="mt-5">{action}</div> : null}
  </div>
);

export default EmptyState;

