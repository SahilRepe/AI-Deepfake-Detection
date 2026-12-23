from pymongo import MongoClient
from datetime import datetime


class MongoDB:
    def __init__(self):
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["deepguard"]
        self.detections = self.db["detections"]
        self.detections.create_index("timestamp")
        print("✅ MongoDB connected")

    def save_detection(self, data):
        data_to_save = data.copy()
        data_to_save["timestamp"] = datetime.now()
        result = self.detections.insert_one(data_to_save)
        return str(result.inserted_id)

    def get_recent_detections(self, limit=10):
        cursor = self.detections.find().sort("timestamp", -1).limit(limit)
        records = []

        for item in cursor:
            item["_id"] = str(item["_id"])
            if "timestamp" in item and hasattr(item["timestamp"], "isoformat"):
                item["timestamp"] = item["timestamp"].isoformat()
            records.append(item)

        return records

    def get_detections_by_type(self, media_type, limit=50):
        cursor = (
            self.detections.find({"mediaType": media_type})
            .sort("timestamp", -1)
            .limit(limit)
        )

        records = []

        for item in cursor:
            item["_id"] = str(item["_id"])
            if "timestamp" in item and hasattr(item["timestamp"], "isoformat"):
                item["timestamp"] = item["timestamp"].isoformat()
            records.append(item)

        return records

    def get_stats(self):
        total = self.detections.count_documents({})
        real = self.detections.count_documents({"verdict": "REAL"})
        fake = self.detections.count_documents({"verdict": "FAKE"})
        uncertain = self.detections.count_documents({"verdict": "UNCERTAIN"})

        return {
            "total": total,
            "real": real,
            "fake": fake,
            "uncertain": uncertain,
            "real_percentage": round((real / total) * 100, 2) if total > 0 else 0,
            "fake_percentage": round((fake / total) * 100, 2) if total > 0 else 0,
            "uncertain_percentage": (
                round((uncertain / total) * 100, 2) if total > 0 else 0
            ),
        }
