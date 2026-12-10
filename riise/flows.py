"""Public disclosure parsers with no identity inference from trade prints."""
from datetime import datetime, timezone


def classify_form4(transaction_code, acquired_disposed, direct_indirect='D'):
    """Only code P + acquired is treated as reported open-market purchase.
    Must still check footnotes, derivatives, amendments, Rule 10b5-1 plans.
    """
    if transaction_code == 'P' and acquired_disposed == 'A':
        return 'REPORTED_PURCHASE_REVIEW_REQUIRED'
    if transaction_code in ('M','A','F'):
        return 'COMPENSATION_OR_OTHER_NON_OPEN_MARKET'
    if transaction_code == 'S' or acquired_disposed == 'D':
        return 'REPORTED_DISPOSAL_REVIEW_REQUIRED'
    return 'UNCLASSIFIED'


def filing_is_known(filed_at, evaluation_time):
    """For backtests, only use after public filing time, never trade date."""
    return datetime.fromisoformat(filed_at.replace('Z','+00:00')) <= datetime.fromisoformat(evaluation_time.replace('Z','+00:00'))


def rank_smart_money_event(event):
    """Evidence classification, not a numerical trade recommendation."""
    if not event.get('filed_at') or not event.get('source_url'):
        return {'status':'INSUFFICIENT_EVIDENCE', 'score':None}
    if event.get('kind')=='form4' and event.get('code')=='P' and event.get('direction')=='A':
        return {'status':'VERIFY_SOURCE_AND_FOOTNOTES', 'score':None}
    if event.get('kind')=='13f':
        return {'status':'DELAYED_HOLDINGS_DISCLOSURE', 'score':None}
    if event.get('kind')=='large_trade':
        return {'status':'BUYER_IDENTITY_UNKNOWN', 'score':None}
    return {'status':'UNCLASSIFIED', 'score':None}
