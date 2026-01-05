CREATE PROCEDURE SelectCustomersByCountryAndCity(IN inCountry VARCHAR(50), IN inCity VARCHAR(15))
BEGIN
    SELECT * FROM customers WHERE country=inCountry AND city=inCity;
END