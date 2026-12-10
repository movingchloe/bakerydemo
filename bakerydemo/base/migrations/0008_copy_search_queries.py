"""검색어 기록(D-6 보존)을 wagtailsearch → wagtailsearchpromotions로 옮긴다.

Wagtail 5는 wagtailsearchpromotions 0004_copy_queries로 이 복사를 했지만 Wagtail 6에서 no-op이 되었다.
Wagtail 2.16에서 8.1로 바로 올리면 wagtailsearch 0008이 원본 Query 테이블을 지워 기록이 사라진다.
그래서 같은 복사를 이 프로젝트 마이그레이션으로 그 사이에 끼워 넣는다(id 유지, 이미 있으면 건너뜀).
"""
from django.db import migrations


def copy_queries(apps, schema_editor):
    OldQuery = apps.get_model("wagtailsearch", "Query")
    OldHits = apps.get_model("wagtailsearch", "QueryDailyHits")
    NewQuery = apps.get_model("wagtailsearchpromotions", "Query")
    NewHits = apps.get_model("wagtailsearchpromotions", "QueryDailyHits")
    if NewQuery.objects.exists():
        return
    NewQuery.objects.bulk_create(
        [NewQuery(id=q.id, query_string=q.query_string) for q in OldQuery.objects.order_by("id")]
    )
    NewHits.objects.bulk_create(
        [NewHits(id=h.id, query_id=h.query_id, date=h.date, hits=h.hits) for h in OldHits.objects.order_by("id")]
    )


class Migration(migrations.Migration):

    dependencies = [
        ("base", "0007_alter_formfield_choices_and_more"),
        ("wagtailsearch", "0006_customise_indexentry"),
        ("wagtailsearchpromotions", "0003_query_querydailyhits"),
    ]

    run_before = [
        ("wagtailsearchpromotions", "0004_copy_queries"),
        ("wagtailsearch", "0007_delete_editorspick"),
    ]

    operations = [
        migrations.RunPython(copy_queries, migrations.RunPython.noop),
    ]
