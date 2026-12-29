"""Optional synthetic demo data. Run only on a deliberately isolated test database."""
import os


def main():
    if os.environ.get('ALLOW_SYNTHETIC_SEED') != '1' or os.environ.get('DATABASE_URL') not in ('sqlite:///:memory:', 'sqlite:///synthetic-demo.db'):
        raise SystemExit('Synthetic seed requires ALLOW_SYNTHETIC_SEED=1 and a dedicated sqlite:///synthetic-demo.db or sqlite:///:memory: database.')
    from app import app
    from models import db, Employee, WarehouseItem, PriceItem, RecurringPayment
    with app.app_context():
        if Employee.query.count() == 0:
            db.session.add(Employee(full_name='Demo Employee 1', position='Demo technician', salary_value=30000))
        if WarehouseItem.query.count() == 0:
            db.session.add(WarehouseItem(name='Demo component', quantity=5, cost_price=1500))
        if PriceItem.query.count() == 0:
            db.session.add(PriceItem(name='Demo service', execution_time='1 час', price=2000))
        if RecurringPayment.query.count() == 0:
            db.session.add(RecurringPayment(category='Demo expense', amount=1500))
        db.session.commit()
    print('Synthetic records created in the explicitly selected demo database.')


if __name__ == '__main__':
    main()
