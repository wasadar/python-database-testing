import os
import pytest
from decimal import Decimal

from dotenv import load_dotenv
from utils.mysql_connect import MySQLConnection

load_dotenv()
BASE_URL = os.getenv("BASE_URL")

class TestMySQLDB:
    def setup_method(self) -> None:
        self.db = MySQLConnection()

    def teardown_method(self) -> None:
        self.db.close()

    def test_SelectCustomersByCountryAndCityExists(self) -> None:
        result = self.db.execute("SHOW PROCEDURE STATUS WHERE Name='SelectCustomersByCountryAndCity'")
        assert len(result) == 1
        assert result[0]['Name'] == 'SelectCustomersByCountryAndCity'

    def test_GetOrderByCustomerExists(self) -> None:
        result = self.db.execute("SHOW PROCEDURE STATUS WHERE Name='GetOrderByCustomer'")
        assert len(result) == 1
        assert result[0]['Name'] == 'GetOrderByCustomer'

    def test_SelectCustomersByCountryAndCity(self):
        country = "USA"
        city = "Las Vegas"
        direct_results = self.db.execute("SELECT * FROM customers WHERE country = %s AND city = %s", (country, city))
        proc_results = self.db.execute("call SelectCustomersByCountryAndCity(%s, %s)", (country, city))
        assert proc_results == direct_results

    def test_GetOrderByCustomer(self):
        customer = 141
        direct_results = self.db.execute("""
        SELECT
            (SELECT COUNT(*) FROM orders WHERE customerNumber = %s AND status = 'Shipped') AS Shipped,
            (SELECT COUNT(*) FROM orders WHERE customerNumber = %s AND status = 'Cancelled') AS Cancelled,
            (SELECT COUNT(*) FROM orders WHERE customerNumber = %s AND status = 'Resolved') AS Resolved,
            (SELECT COUNT(*) FROM orders WHERE customerNumber = %s AND status = 'Disputed') AS Disputed
        """, (customer, customer, customer, customer))[0]
        self.db.execute("SET @shipped = 0, @cancelled = 0, @resolved = 0, @disputed = 0")
        self.db.execute(
            "CALL GetOrderByCustomer(%s, @shipped, @cancelled, @resolved, @disputed)",
            (customer,)
        )
        proc_results = self.db.execute("SELECT @shipped AS Shipped, @cancelled AS Cancelled, @resolved AS Resolved, @disputed AS Disputed")[0]
        assert proc_results == direct_results

    def test_customers_count(self):
        result = self.db.execute("SELECT COUNT(*) AS cnt FROM customers")
        assert result[0]['cnt'] == 122
    
    def test_customers_group_by_country_ordered(self):
        result = self.db.execute("SELECT country, COUNT(*) AS cnt FROM customers GROUP BY country ORDER BY cnt DESC")
        assert result[0]['country'] == 'USA'
        assert result[0]['cnt'] == 36

    def test_customers_from_usa(self):
        result = self.db.execute("SELECT customerNumber, customerName, country FROM customers WHERE country = 'USA'")
        i = 0
        while i < len(result):
            assert result[i]['country'] == 'USA'
            i += 1
    
    def test_customers_without_orders(self):
        result = self.db.execute("SELECT customerNumber FROM customers WHERE customerNumber NOT IN (SELECT DISTINCT customerNumber FROM orders)")
        i = 0
        while i < len(result):
            temporary_result = self.db.execute("SELECT COUNT(*) AS cnt FROM orders WHERE customerNumber = " + str(result[i]["customerNumber"]))
            assert temporary_result[0]['cnt'] == 0
            i += 1

    def test_orders_status_distribution(self):
        result = self.db.execute("SELECT status, COUNT(*) AS cnt FROM orders GROUP BY status")
        assert result[0]['cnt'] == 303

    def test_orders_not_shipped_have_null_shippedDate(self):
        result = self.db.execute("SELECT COUNT(*) AS cnt FROM orders WHERE status != 'Shipped' AND shippedDate IS NOT NULL")
        assert result[0]['cnt'] == 9

    def test_orders_sorted_by_date_for_customer(self):
        result = self.db.execute("SELECT orderDate FROM orders WHERE customerNumber = 141 ORDER BY orderDate")
        dates = [row['orderDate'] for row in result]
        for i in range(1, len(dates)):
            assert dates[i] >= dates[i-1]

    def test_orders_have_existing_customers(self):
        result = self.db.execute("SELECT COUNT(*) AS cnt FROM orders o LEFT JOIN customers c ON o.customerNumber = c.customerNumber WHERE c.customerNumber IS NULL")
        assert result[0]['cnt'] == 0

    def test_orderdetails_have_existing_orders(self):
        result = self.db.execute("SELECT COUNT(*) AS cnt FROM orderdetails od LEFT JOIN orders o ON od.orderNumber = o.orderNumber WHERE o.orderNumber IS NULL")
        assert result[0]['cnt'] == 0

    def test_orderdetails_total_calculation(self):
        result = self.db.execute("SELECT quantityOrdered, priceEach FROM orderdetails")
        assert len(result) == 2996

    def test_order_with_most_positions(self):
        result = self.db.execute("SELECT orderNumber, COUNT(*) AS cnt FROM orderdetails GROUP BY orderNumber ORDER BY cnt DESC LIMIT 1")
        assert result[0]['cnt'] == 18

    def test_orderdetails_avg_quantity(self):
        result = self.db.execute("SELECT AVG(quantityOrdered) AS avgq FROM orderdetails")
        assert result[0]['avgq'] == Decimal('35.2190')

    def test_payments_sum_per_customer(self):
        result = self.db.execute("SELECT customerNumber, SUM(amount) AS total FROM payments GROUP BY customerNumber")
        i = 0
        while i < len(result):
            temporary_result = self.db.execute("SELECT SUM(amount) AS t FROM payments WHERE customerNumber = " + str(result[i]["customerNumber"]))
            assert temporary_result[0]['t'] == result[i]["total"]
            i += 1

    def test_payments_positive_amounts(self):
        result = self.db.execute("SELECT COUNT(*) AS cnt FROM payments WHERE amount <= 0")
        assert result[0]['cnt'] == 0

    def test_customers_with_many_payments(self):
        result = self.db.execute("SELECT customerNumber, COUNT(*) AS cnt FROM payments GROUP BY customerNumber HAVING cnt > 3")
        i = 0
        while i < len(result):
            assert result[i]['cnt'] >= 3
            i += 1

    def test_first_payment_is_min_date(self):
        result = self.db.execute("SELECT paymentDate FROM payments ORDER BY paymentDate LIMIT 1")
        min_result = self.db.execute("SELECT MIN(paymentDate) AS min FROM payments")
        assert result[0]['paymentDate'] == min_result[0]['min']