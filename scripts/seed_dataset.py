"""Seed sample dataset and train initial model."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db_init import init_database
from services.dataset_service import process_upload, log_upload, delete_dataset
from services.ml_service import train_model


class FileWrapper:
    def __init__(self, path):
        self.path = path
        self.filename = os.path.basename(path)
        self._fp = open(path, 'rb')

    def save(self, dest):
        import shutil
        shutil.copy(self.path, dest)


if __name__ == '__main__':
    init_database()
    sample = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sample_dataset.csv')
    if os.path.exists(sample):
        delete_dataset()
        fw = FileWrapper(sample)
        result = process_upload(fw, 'system')
        if result.get('success'):
            train = train_model()
            log_upload(result, train.get('accuracy', 0) if train.get('success') else 0)
            print(f"Seeded {result['imported_records']} records. Model accuracy: {train.get('accuracy', 'N/A')}%")
        else:
            print("Seed failed:", result.get('errors'))
    else:
        print("sample_dataset.csv not found")
