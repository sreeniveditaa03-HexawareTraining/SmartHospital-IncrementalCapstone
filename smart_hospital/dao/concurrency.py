"""Concurrent I/O-bound workflows using ThreadPoolExecutor and asyncio."""

from __future__ import annotations

import asyncio
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import time


class ConcurrencyRunner:
    """Runs the four required concurrency scenarios with before/after timestamps."""

    @staticmethod
    def _build_doctor_schedule(doctor_id: int) -> dict:
        time.sleep(0.05)
        return {"doctor_id": doctor_id, "slots_checked": 8}

    def parallel_daily_schedule_build(self, doctor_ids: list[int]) -> list[dict]:
        start_ts = datetime.now().isoformat()
        results: list[dict] = []
        with ThreadPoolExecutor(max_workers=max(1, min(8, len(doctor_ids) or 1))) as pool:
            futures = [pool.submit(self._build_doctor_schedule, doc_id) for doc_id in doctor_ids]
            for fut in as_completed(futures):
                results.append(fut.result())
        end_ts = datetime.now().isoformat()
        print(f"[Parallel Daily Schedule] Start: {start_ts} | End: {end_ts} | Count: {len(results)}")
        return results

    @staticmethod
    async def _send_single_sms(patient_id: int) -> str:
        await asyncio.sleep(0.03)
        return f"SMS sent to Patient #{patient_id}"

    async def _bulk_sms_async(self, patient_ids: list[int]) -> list[str]:
        tasks = [self._send_single_sms(pid) for pid in patient_ids]
        return list(await asyncio.gather(*tasks))

    def bulk_sms_appointment_reminders(self, patient_ids: list[int]) -> list[str]:
        start_ts = datetime.now().isoformat()
        output = asyncio.run(self._bulk_sms_async(patient_ids))
        end_ts = datetime.now().isoformat()
        print(f"[Bulk SMS Reminders] Start: {start_ts} | End: {end_ts} | Sent: {len(output)}")
        return output

    @staticmethod
    def _reconcile_clinic(clinic_id: int) -> dict:
        time.sleep(0.04)
        return {"clinic_id": clinic_id, "status": "RECONCILED"}

    def nightly_billing_reconciliation(self, clinic_ids: list[int]) -> list[dict]:
        start_ts = datetime.now().isoformat()
        workers = max(1, len(clinic_ids))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(self._reconcile_clinic, cid) for cid in clinic_ids]
            results = [f.result() for f in futures]
        end_ts = datetime.now().isoformat()
        print(f"[Nightly Billing Reconciliation] Start: {start_ts} | End: {end_ts} | Clinics: {len(results)}")
        return results

    def dashboard_load(self) -> dict:
        start_ts = datetime.now().isoformat()
        widgets = {
            "todays_appointments": lambda: 24,
            "revenue": lambda: 18500.00,
            "low_stock_prescriptions": lambda: 3,
            "doctor_utilization": lambda: "82%",
        }
        loaded: dict = {}
        with ThreadPoolExecutor(max_workers=4) as pool:
            future_map = {pool.submit(fn): name for name, fn in widgets.items()}
            for fut in as_completed(future_map):
                loaded[future_map[fut]] = fut.result()
        end_ts = datetime.now().isoformat()
        print(f"[Dashboard Load] Start: {start_ts} | End: {end_ts} | Widgets: {list(loaded.keys())}")
        return loaded
