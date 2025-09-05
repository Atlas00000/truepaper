from celery import shared_task, chain
from time import sleep


@shared_task(name='processing.ocr')
def task_ocr(document_id: int) -> dict:
    sleep(1)
    return {'document_id': document_id, 'text': f'OCR text for doc {document_id}'}


@shared_task(name='processing.nlp')
def task_nlp(payload: dict) -> dict:
    sleep(1)
    text = payload.get('text', '')
    entities = [{'label': 'ORG', 'text': 'Acme'}] if text else []
    payload.update({'entities': entities})
    return payload


@shared_task(name='processing.features')
def task_features(payload: dict) -> dict:
    sleep(1)
    features = {'length': len(payload.get('text', ''))}
    payload.update({'features': features})
    return payload


def start_processing_chain(document_id: int):
    workflow = chain(task_ocr.s(document_id), task_nlp.s(), task_features.s())
    result = workflow.apply_async()
    return result.id
