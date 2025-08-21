docker cp ai-sales.sql psql:/tmp/ai-sales.sql
docker exec -it psql psql -U postgres -f /tmp/ai-sales.sql
