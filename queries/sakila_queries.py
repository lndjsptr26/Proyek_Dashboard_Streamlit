QUERY_MASTER_SAKILA = """
SELECT
    r.rental_id,
    r.rental_date,
    p.payment_id,
    p.amount,
    cu.customer_id,
    CONCAT(cu.first_name, ' ', cu.last_name) AS customer_name,
    cu.email,
    co.country,
    ca.name AS category,
    f.title AS film_title,
    f.rating
FROM rental r
LEFT JOIN payment p ON r.rental_id = p.rental_id
JOIN customer cu ON r.customer_id = cu.customer_id
JOIN address a ON cu.address_id = a.address_id
JOIN city ci ON a.city_id = ci.city_id
JOIN country co ON ci.country_id = co.country_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
JOIN film_category fc ON f.film_id = fc.film_id
JOIN category ca ON fc.category_id = ca.category_id
"""