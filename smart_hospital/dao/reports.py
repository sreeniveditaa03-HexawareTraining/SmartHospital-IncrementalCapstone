"""In-memory analytics and report generator for SmartHospital."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal


class ReportGenerator:
    """Computes summary reports from loaded collections."""

    @staticmethod
    def find_most_booked_doctors(appts: list[dict], top_n: int = 5) -> list[tuple[int, int]]:
        if not appts or top_n <= 0:
            return []
        counts = Counter(int(a["DoctorID"]) for a in appts if a.get("DoctorID") is not None)
        return counts.most_common(top_n)

    @staticmethod
    def get_monthly_revenue_report(bills: list[dict]) -> dict[str, Decimal]:
        if not bills:
            return {}
        totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        for b in bills:
            bill_date = b.get("BillDate")
            if isinstance(bill_date, str):
                bill_date = datetime.fromisoformat(bill_date).date()
            key = bill_date.strftime("%Y-%m") if bill_date else "UNKNOWN"
            totals[key] += Decimal(str(b.get("Amount", 0)))
        return dict(sorted(totals.items()))

    @staticmethod
    def get_patients_with_no_recent_visit(
        patients: list[dict], appts: list[dict], months: int = 6
    ) -> list[dict]:
        if not patients:
            return []
        cutoff = datetime.now() - timedelta(days=months * 30)
        latest_visit: dict[int, datetime] = {}
        for a in appts:
            pid = a.get("PatientID")
            dt = a.get("AppointmentDate")
            if pid is None or dt is None:
                continue
            if isinstance(dt, str):
                dt = datetime.fromisoformat(dt)
            if pid not in latest_visit or dt > latest_visit[pid]:
                latest_visit[pid] = dt

        result: list[dict] = []
        for p in patients:
            pid = p.get("PatientID")
            last_dt = latest_visit.get(pid)
            if last_dt is None or last_dt < cutoff:
                result.append(p)
        return result

    @staticmethod
    def get_prescription_frequency(prescriptions: list[dict]) -> list[tuple[str, int]]:
        if not prescriptions:
            return []
        counts: dict[str, int] = {}
        for rx in prescriptions:
            med = str(rx.get("MedicineName", "")).strip()
            if med:
                counts[med] = counts.get(med, 0) + 1
        return sorted(counts.items(), key=lambda item: item[1], reverse=True)

    @staticmethod
    def get_average_fee_by_specialization(doctors: list[dict]) -> dict[str, Decimal]:
        if not doctors:
            return {}
        grouped: dict[str, list[Decimal]] = defaultdict(list)
        for d in doctors:
            spec = str(d.get("Specialization", "General")).strip()
            grouped[spec].append(Decimal(str(d.get("ConsultationFee", 0))))
        return {
            spec: (sum(fees) / Decimal(len(fees))).quantize(Decimal("0.01"))
            for spec, fees in grouped.items()
            if fees
        }

    @staticmethod
    def get_cancelled_appointment_rate(appts: list[dict]) -> float:
        if not appts:
            return 0.0
        cancelled_count = sum(
            1 for a in appts if str(a.get("Status", "")).upper() == "CANCELLED"
        )
        return round((cancelled_count / len(appts)) * 100.0, 2)
