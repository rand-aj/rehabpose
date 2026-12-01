import type { CameraQualityReport, CriterionResult } from "../types/camera.types";

interface Props {
  report: CameraQualityReport | null;
}

function toFriendlyAlert(c: CriterionResult): string {
  switch (c.name) {
    case "partial_occlusion":
      return "Vücudunuzun ve kolunuzun tamamı kadrajda görünmüyor. Lütfen biraz geri çekilin.";
    case "camera_angle":
      return "Lütfen kamerayı tam karşınıza yerleştirin.";
    case "lighting":
      return c.message.includes("karanlık") || c.message.includes("yetersiz")
        ? "Ortam çok karanlık. Lütfen ışığı açın."
        : "Işık çok parlak. Lütfen doğrudan ışık kaynağından uzaklaşın.";
    default:
      return c.message;
  }
}

export function CameraQualityPanel({ report }: Props) {
  if (!report) return null;

  const invalidItems = report.criteria.filter((c) => c.status === "INVALID");

  if (report.can_start_exercise) {
    return (
      <div className="alert-card alert-card--success" role="status">
        <div className="alert-card-header">
          <span>✓</span>
          <span>Kamera kurulumu tamamlandı. Artık egzersize başlayabilirsiniz.</span>
        </div>
      </div>
    );
  }

  return (
    <div className="alert-card alert-card--camera" role="alert">
      <div className="alert-card-header">
        <span>⚠</span>
        <span>Kamera Uyarısı</span>
      </div>

      {invalidItems.length > 0 ? (
        <ul className="alert-card-list">
          {invalidItems.map((item) => (
            <li key={item.name}>{toFriendlyAlert(item)}</li>
          ))}
        </ul>
      ) : (
        <div style={{ fontSize: "0.74rem", lineHeight: 1.45 }}>
          Lütfen kameranın karşısına geçin ve üst vücudunuzun tamamen göründüğünden emin olun.
        </div>
      )}
    </div>
  );
}
