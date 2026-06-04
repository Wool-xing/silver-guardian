import { useTranslation } from "react-i18next";

interface PaginationProps {
  page: number;
  pages: number;
  total: number;
  pageSize: number;
  onPageChange: (page: number) => void;
}

export default function Pagination({ page, pages, total, pageSize, onPageChange }: PaginationProps) {
  const { t } = useTranslation();

  if (pages <= 1) return null;

  const start = (page - 1) * pageSize + 1;
  const end = Math.min(page * pageSize, total);

  return (
    <div className="flex items-center justify-between pt-4 mt-4 border-t border-gray-100">
      <span className="text-xs text-gray-400">
        {t("pagination.showing", { start, end, total })}
      </span>
      <div className="flex gap-1">
        <button
          onClick={() => onPageChange(page - 1)}
          disabled={page <= 1}
          className="px-3 py-1.5 text-xs border border-gray-200 rounded-lg disabled:opacity-30 disabled:cursor-not-allowed hover:bg-gray-50"
        >
          {t("pagination.prev")}
        </button>
        {Array.from({ length: Math.min(pages, 7) }, (_, i) => {
          let pageNum: number;
          if (pages <= 7) {
            pageNum = i + 1;
          } else if (page <= 4) {
            pageNum = i + 1;
          } else if (page >= pages - 3) {
            pageNum = pages - 6 + i;
          } else {
            pageNum = page - 3 + i;
          }
          return (
            <button
              key={pageNum}
              onClick={() => onPageChange(pageNum)}
              className={`px-3 py-1.5 text-xs border rounded-lg ${
                pageNum === page
                  ? "bg-blue-600 text-white border-blue-600"
                  : "border-gray-200 hover:bg-gray-50 text-gray-600"
              }`}
            >
              {pageNum}
            </button>
          );
        })}
        <button
          onClick={() => onPageChange(page + 1)}
          disabled={page >= pages}
          className="px-3 py-1.5 text-xs border border-gray-200 rounded-lg disabled:opacity-30 disabled:cursor-not-allowed hover:bg-gray-50"
        >
          {t("pagination.next")}
        </button>
      </div>
    </div>
  );
}
