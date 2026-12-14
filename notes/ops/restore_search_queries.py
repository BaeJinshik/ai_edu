"""검색어 기록 복원 — 실제 DB를 올린 직후 한 번 실행한다(복사본 리허설에서 검증한 코드).

Wagtail 2.16 → 8.1을 한 번에 건너면 Wagtail 마이그레이션 순서상 옛 검색어 테이블(wagtailsearch_query ·
wagtailsearch_querydailyhits)이 새 모델로 복사되기 전에 지워져 기록 3개(chocolate · london · circus)와 일별 횟수가 사라진다.
백업(`bakerydemodb.before`)의 값 그대로 ORM으로 복원한다(id · 날짜 · 횟수 동일). 이미 Query 행이 있으면 아무것도 하지 않는다.

    .\\.venv312\\Scripts\\python.exe manage.py shell -c "exec(open(r'notes\\ops\\restore_search_queries.py', encoding='utf-8').read())"
"""
import datetime
import sqlite3

from wagtail.contrib.search_promotions.models import Query, QueryDailyHits

BACKUP = r'bakerydemodb.before'

backup = sqlite3.connect(BACKUP)
queries = backup.execute('select id, query_string from wagtailsearch_query order by id').fetchall()
hits = backup.execute('select id, date, hits, query_id from wagtailsearch_querydailyhits order by id').fetchall()
print('백업의 검색어:', queries, '| 일별 횟수:', hits)
if Query.objects.exists():
    print('이미 Query 행이 있어 복원하지 않는다:', Query.objects.count())
else:
    for query_id, text in queries:
        Query.objects.create(id=query_id, query_string=text)
    for hit_id, date, count, query_id in hits:
        QueryDailyHits.objects.create(id=hit_id, query_id=query_id, date=datetime.date.fromisoformat(date), hits=count)
    print('복원:', Query.objects.count(), 'queries,', QueryDailyHits.objects.count(), 'daily hits')
