create table if not exists items(id serial primary key, name text);
truncate items restart identity;
insert into items(name) values ('Apple'),('Banana'),('Cherry');
grant all on items to demo;
