export default function JobCard({
  title,
  employer,
  location,
  applyLink,
  publisher,
}) {
  return (
    <a
      href={applyLink}
      target="_blank"
      rel="noopener noreferrer"
      className="glass-card p-5 block hover:shadow-md transition-shadow duration-150"
    >
      <h3 className="text-sm font-semibold text-ink truncate">
        {title}
      </h3>

      <p className="text-xs text-muted mt-1">
        {employer}
      </p>

      <p className="text-xs text-muted mt-0.5">
        {location}
      </p>

      {publisher && (
        <span className="inline-block mt-3 text-[11px] px-2 py-0.5 rounded-full bg-sage/15 text-sage-dark">
          via {publisher}
        </span>
      )}
    </a>
  );
}