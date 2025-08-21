docker cp SQL/ai-cus-srv.ddl.sql psql-aicustomsrv:/tmp/ai-cus-srv.ddl.sql
docker exec -it psql-aicustomsrv psql -U postgres -f /tmp/ai-cus-srv.ddl.sql
