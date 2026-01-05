CREATE PROCEDURE GetOrderByCustomer(
        IN customerN INT,
    OUT shipped INT,
    OUT cancelled INT,
    OUT resolved INT,
    OUT disputed INT)
BEGIN
    SELECT count(*) INTO shipped FROM orders WHERE customerNumber=customerN AND status = 'Shipped';
    SELECT count(*) INTO cancelled FROM orders WHERE customerNumber=customerN AND status = 'Cancelled';
    SELECT count(*) INTO resolved FROM orders WHERE customerNumber=customerN AND status = 'Resolved';
    SELECT count(*) INTO disputed FROM orders WHERE customerNumber=customerN AND status = 'Disputed';
END