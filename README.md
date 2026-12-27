# 🌱 Eco Share – Product Rental Platform

## 📌 About the Project

**Eco Share** is a web-based product rental platform developed to encourage sharing and reusing products instead of purchasing them.

The platform connects product owners who want to rent out their unused products with renters who need products for a specific period.

Owners can upload product details, images, descriptions, categories, and rental prices per day. Renters can log in, explore available products, view product information, and request products for rent.

Eco Share also provides a complete rental management workflow, including booking requests, product delivery, receiving confirmation, product returns, damage inspection, complaints, and payment confirmation.

Eco Share aims to promote a sharing economy, reduce unnecessary purchases, and encourage sustainable living.

## 🎯 Objectives

- Develop an online platform for renting and sharing products.
- Allow owners to list their products for rent.
- Enable renters to browse and request available products.
- Display product details, images, descriptions, and rental prices.
- Manage the complete rental lifecycle.
- Provide separate dashboards for owners and renters.
- Maintain rental and payment-related information.
- Promote the reuse of resources.
- Encourage sustainable and affordable consumption.

## 👥 User Roles

The system supports two types of users:

### 1. Owner

Owners can list their products and manage rental activities.

**Features:**

- Log in using owner credentials.
- Access the owner dashboard.
- Upload product images.
- Add product names and descriptions.
- Select product categories.
- Set rental prices per day.
- View rental requests.
- Accept or reject rental requests.
- Confirm product delivery.
- Confirm returned products.
- Inspect returned products.
- Submit damage complaints with evidence.
- Generate damage bills.
- Confirm payment received.

### 2. Renter

Renters can explore products and manage their rentals.

**Features:**

- Log in using renter credentials.
- Access the renter dashboard.
- View available rental products.
- Explore product images and descriptions.
- Check product categories and rental prices.
- Select rental dates.
- Submit rental requests.
- View booking status.
- Confirm product receipt.
- Request product return.
- Respond to damage complaints.
- View damage bills.
- Respond to payment requests.

## ✨ Key Features

- **Separate Login:** Different login access for Owners and Renters.
- **Owner Dashboard:** Allows owners to upload and manage products.
- **Renter Dashboard:** Allows renters to explore available products.
- **Product Listing:** Owners can add product details and images.
- **Product Categories:** Products can be organized into different categories.
- **Daily Rental Pricing:** Owners can specify rental prices per day.
- **Rental Requests:** Renters can request products for selected dates.
- **Request Management:** Owners can accept or reject rental requests.
- **Delivery Management:** Owners can confirm product delivery.
- **Receiving Confirmation:** Renters can acknowledge product receipt.
- **Return Management:** Renters can request returns and owners can confirm receipt.
- **Product Inspection:** Owners can inspect returned products.
- **Damage Complaint:** Owners can report product damage and provide evidence.
- **Complaint Response:** Renters can accept or reject damage complaints.
- **Damage Bill:** Owners can generate bills for accepted damage claims.
- **Payment Confirmation:** Owners can confirm when payment has been received.
- **MySQL Database:** Stores user, product, rental, and lifecycle information.

## 🔄 Rental Management Workflow

The platform follows a step-by-step rental process:

1. **Product Upload:** Owner uploads a product with its details, image, category, and rental price.
2. **Product Browsing:** Renter views available products on the renter dashboard.
3. **Rental Request:** Renter selects rental dates and submits a booking request.
4. **Request Approval:** Owner reviews and accepts or rejects the request.
5. **Product Delivery:** Owner delivers the product and confirms delivery through the owner dashboard.
6. **Product Receiving:** Renter receives the product and confirms receipt.
7. **Return Request:** After using the product, renter submits a return request.
8. **Return Confirmation:** Owner receives the product and confirms its return.
9. **Product Inspection:** Owner checks the returned product and marks its condition as Good or Damaged.
10. **Damage Complaint:** If damage is found, owner submits a complaint with a description and supporting evidence.
11. **Complaint Response:** Renter reviews the complaint and accepts or rejects it.
12. **Damage Bill:** For an accepted complaint, owner generates a damage bill.
13. **Payment Response:** Renter responds to the payment request.
14. **Payment Received:** After receiving payment, owner confirms the payment status.

## 🛠️ Technologies Used

| Technology | Purpose                              |
| ---------- | ------------------------------------ |
| HTML       | Frontend structure                   |
| CSS        | Website styling                      |
| Python     | Backend programming                  |
| Flask      | Python web framework                 |
| MySQL      | Database management                  |
| Werkzeug   | File handling and password utilities |
| Jinja2     | Dynamic HTML templates               |

## 📂 Project Structure

```
Eco-Share/
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── owner_dashboard.html
│   ├── renter_dashboard.html
│   ├── owner_delivery.html
│   ├── renter_receiving.html
│   ├── renter_return.html
│   ├── owner_return.html
│   ├── owner_inspection.html
│   ├── owner_complaint.html
│   ├── renter_complaint.html
│   ├── owner_damage_bill.html
│   └── other HTML files
│
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── static/
│       └── uploads/
│
├── database/
│   └── database.sql
│
└── README.md
```

*Note: This is a general representation. Actual filenames and folders may differ depending on the project implementation.*

## ⚙️ System Requirements

Before running the project, make sure you have installed:

- Python 3.x
- MySQL Server
- Visual Studio Code
- Web Browser
- MySQL Workbench (optional)

## 🌍 Future Enhancements

The following features can be added in future versions:

- Online payment gateway integration.
- Product search and filtering.
- Product availability tracking.
- Rental history.
- User reviews and ratings.
- Email and SMS notifications.
- Rental reminders.
- Improved security and authentication.
- Admin dashboard.
- Reports and analytics.

## 💡 Project Vision

Our vision is to create a platform where people can share and rent products easily rather than purchasing items they may only need temporarily.

Eco Share promotes sustainability by encouraging people to reuse available resources, reduce waste, and make better use of products.

**Share More. Waste Less. Live Sustainably. 🌱**

---

## 📌 Project Information

| Details            | Description                       |
| ------------------ | --------------------------------- |
| Project Name       | Eco Share                         |
| Project Type       | Web-Based Product Rental Platform |
| Frontend           | HTML, CSS                         |
| Backend            | Python Flask                      |
| Database           | MySQL                             |
| User Roles         | Owner and Renter                  |
| Main Functionality | Product Rental and Management     |
| Purpose            | Product Sharing and Rental        |

---

**Eco Share – Making Sharing Simple and Sustainable! 🌱**