from app.modules.exercises.models.exercise_definition import (
    CameraSetupGuide,
    ExerciseDefinition,
)

_EXERCISES: dict[str, ExerciseDefinition] = {
    "elbow_flexion": ExerciseDefinition(
        id="elbow_flexion",
        name="Dirsek Fleksiyonu ve Ekstansiyonu",
        description="Dirsek ekleminin kontrollü dikey düzlemde bükülüp açılması.",
        target_landmarks=["shoulder", "elbow", "wrist", "hip"],
        standing_posture="Üst kolunuz gövdenize yakın olacak şekilde kameraya doğru veya hafif açılı dik durun.",
        execution_steps=[
            "Kolunuz yanınızda aşağı doğru uzanmış olarak başlayın.",
            "Omzunuzu kaldırmadan bileğinizi omzunuza doğru yaklaştırarak dirseğinizi yavaşça bükün.",
            "En rahat bükülme noktasında kısa bir süre bekleyin.",
            "Ön kolunuzu yavaşça başlangıç pozisyonuna indirin.",
        ],
        camera_setup=CameraSetupGuide(
            distance_m="1.5 - 2.8 m",
            angle_deg="0 - 45 derece",
            lighting_lux="50 - 1200 Lüks",
            framing_notes="Baştan kalçaya kadar üst vücudunuzun ve aktif kolunuzun tamamının görünür olduğundan emin olun.",
        ),
        illustration_url="/images/exercises/elbow_flexion.svg",
    ),
    "shoulder_flexion": ExerciseDefinition(
        id="shoulder_flexion",
        name="Omuz Fleksiyonu ve Ekstansiyonu",
        description="Düz kolun yana açılmadan vücudun tam önünde ileri ve yukarı doğru kaldırılıp kontrollü indirilmesi.",
        target_landmarks=["shoulder", "elbow", "wrist", "hip"],
        standing_posture="Kameraya hafif yan açılı (30° - 45°) dik durun; kolunuz yanınızda serbest, avuç içiniz vücudunuza dönük olsun.",
        execution_steps=[
            "Kolunuz yanınızda aşağı doğru düz bir şekilde başlayın.",
            "Dirseğinizi bükmeden ve kolunuzu yana açmadan, tam önünüzden ileri ve yukarı (baş hizasının üstüne) doğru düz kaldırın.",
            "Gövdenizi geriye eğmekten veya omzunuzu yukarı çekmekten kaçının.",
            "Kolunuzu yine önünüzdeki düz hat boyunca yavaşça başlangıç pozisyonuna indirin.",
        ],
        camera_setup=CameraSetupGuide(
            distance_m="1.5 - 2.8 m",
            angle_deg="30 - 45 derece (hafif yan)",
            lighting_lux="50 - 1200 Lüks",
            framing_notes="Öne ve yukarı uzanan kolunuz başınızın üstündeyken bile kadraj içinde kalmalıdır; gövde, kalça, omuz, dirsek ve bileğin net görünmesini sağlayın.",
        ),
        illustration_url="/images/exercises/shoulder_flexion.svg",
    ),
}


class ExerciseService:
    """Provides supported exercise definitions and instructions."""

    def list_exercises(self) -> list[ExerciseDefinition]:
        return list(_EXERCISES.values())

    def get_exercise(self, exercise_id: str) -> ExerciseDefinition | None:
        return _EXERCISES.get(exercise_id)
