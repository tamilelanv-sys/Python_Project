create database training1;
use training1;
create table products(
	productid int primary key ,
    productname varchar(20),
    category varchar(20),
    price float ,
    stock int,
    rating decimal(2,1),
    discount int
);
insert into products(productid,productname,category,price,stock,rating,discount)
values 
(101, 'Samsung Phone', 'Electronics', 25000, 15, 4.5, 10),
(102, 'Nike Shoes', 'Fashion', 3500, 25, 4.2, 15),
(103, 'Apple iPhone', 'Electronics', 75000, 8, 4.8, NULL),
(104, 'Puma T-Shirt', 'Fashion', 1200, 40, 3.9, 20),
(105, 'Dell Laptop', 'Electronics', 55000, 5, 4.6, 5),
(106, 'Wooden Chair', 'Furniture', 4500, 12, 4.1, NULL),
(107, 'Samsung TV', 'Electronics', 42000, 0, 4.3, 12),
(108, 'Office Table', 'Furniture', 8500, 10, 4.0, 8),
(109, 'Adidas Shoes', 'Fashion', 5000, 18, 4.7, 10),
(110, 'HP Laptop', 'Electronics', 48000, 7, 4.4, NULL);
select * from products;
select productname , price , rating 
from products 
where (category='Electronics' or category='Fashion') 
	and price between 3000 and 60000 
    and rating>4.2 
    and stock>0 
order by rating desc;

select * from products
where stock>0 and category !='Furniture'
order by price desc 
limit 3;

select 
	min(price) as minimun_price,
	max(price) as maximum_price,
	avg(price) as averege_prrice,
	sum(stock) as total_stock
from products
where category='Electronics' and discount is not NULL;
select*from products 
where (productname like 'S%' or productname like '%Laptop') and stock!=0 ;
    
update products 
set price=price+(price*10/100)
where category = 'Electronics' 
and rating>4.4 
and (discount is null or discount<10);

select*from products
where stock=0
or (rating <4.0 and price <1500);
delete from products 
where stock=0
or (rating <4.0 and price <1500);
