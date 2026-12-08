echo "Migrating to DB"

python manage.py migrate

echo "🤖🤖🤖 STARTING SERVER 🤖🤖🤖"

exec gunicorn tasks_proj.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2
