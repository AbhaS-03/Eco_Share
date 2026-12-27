USE ecoshare;

CREATE TABLE IF NOT EXISTS rental_lifecycle (
  rental_id INT PRIMARY KEY,
  owner_delivered TINYINT(1) NOT NULL DEFAULT 0,
  delivered_date DATE NULL,
  renter_received TINYINT(1) NOT NULL DEFAULT 0,
  received_date DATE NULL,
  return_requested TINYINT(1) NOT NULL DEFAULT 0,
  return_request_date DATE NULL,
  renter_return_note TEXT NULL,
  owner_return_received TINYINT(1) NOT NULL DEFAULT 0,
  owner_return_received_date DATE NULL,
  inspection_status ENUM('Pending','Good','Damaged') NOT NULL DEFAULT 'Pending',
  inspection_note TEXT NULL,
  complaint_description TEXT NULL,
  complaint_image VARCHAR(255) NULL,
  renter_complaint_response ENUM('Pending','Accepted','Rejected') NULL,
  renter_complaint_note TEXT NULL,
  damage_amount DECIMAL(10,2) NULL,
  damage_bill_description TEXT NULL,
  renter_payment_response ENUM('Pending','Yes','No') NULL,
  owner_payment_confirmation ENUM('Pending','Yes','No') NULL,
  CONSTRAINT fk_lifecycle_rental FOREIGN KEY (rental_id)
    REFERENCES rentals(rental_id) ON DELETE CASCADE
);
