import datetime
from bson import ObjectId
from flask import redirect, render_template, Flask, session,request
import pymongo
import re
import bcrypt
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "key"
my_client = pymongo.MongoClient("mongodb://localhost:27017")
my_database = my_client["Food_Truck"]
admin_collection = my_database["admin"]
food_truck_collection = my_database["food_truck"]
customer_collection = my_database["customer"]
locations_collection = my_database["locations"]
delivery_boy_collection = my_database["delivery_boy"]
category_collection = my_database["category"]
food_items_collection = my_database['food_items']
food_orders_collections = my_database['food_order']
order_items_collections = my_database['order_item']
payments_collection = my_database['payment']

import os


app_root = os.path.dirname(os.path.abspath(__file__))
profiles_path = app_root+"/static/profiles"
pictures_path = app_root+"/static/pictures"


query = {}
count = admin_collection.count_documents(query)
if count == 0:
    query = {"username": "admin", "password": "admin"}
    admin_collection.insert_one(query)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/admin_login")
def admin_login():
    message=request.args.get("message")
    if message == None:
        message = ""
    return render_template("admin_login.html", message=message)

@app.route("/admin_login_action", methods=['post'])
def admin_login_action():
    username = request.form.get("username")
    password = request.form.get("password")
    query = {"username":username, "password":password}
    count = admin_collection.count_documents(query)
    if count>0:
        admin = admin_collection.find_one(query)
        session['admin_id'] = str(admin['_id'])
        session['role'] = "admin"
        return redirect("/admin_home")

    else:
        return redirect("/admin_login?message=invalid login details")


@app.route("/admin_home")
def admin_home():
    return render_template("admin_home.html")


@app.route("/food_truck_login")
def food_truck_login():
    return render_template("food_truck_login.html")

@app.route("/food_truck_login_action", methods=['post'])
def food_truck_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    query = {"email":email}
    user = food_truck_collection.find_one({'email': email})
    if user and check_password_hash(user['password'], password):
        food_truck = food_truck_collection.find_one(query)
        if food_truck["status"] == "Verified":
           session['food_truck_id'] = str(food_truck['_id'])
           session['role'] = 'food_truck'
           return redirect ("/food_truck_home")
        else:
            return render_template("message.html", message="Your Account Is Not Verified")
    else:
        return render_template("message.html", message="invalid login details")


@app.route("/food_truck_home")
def food_truck_home():
    return render_template("/food_truck_home.html")


@app.route("/food_truck_registration")
def food_truck_registration():
    locations = locations_collection.find()
    locationId = request.args.get("locationId")
    location = locations_collection.find_one({"_id":ObjectId(locationId)})
    return render_template("food_truck_registration.html",locations=locations,locationId=locationId,location=location)


@app.route("/food_truck_registration_action", methods=['post'])
def food_truck_registration_action():
        truck_name = request.form.get("truck_name")
        owner_name = request.form.get("owner_name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        if password!=confirm_password:
            return render_template("message.html",message="Password and confirm password not matched")
        phone = request.form.get("phone")
        locationId = request.form.get("locationId")
        city = request.form.get("city")
        zipcode = request.form.get("zipcode")
        state = request.form.get("state")
        address = request.form.get("address")
        hashed_password = generate_password_hash(password)
        foodCategory=request.form.get("foodCategory")

        status = "Not Verified"
        query = {"email": email,"phone":phone}
        count = food_truck_collection.count_documents(query)
        if count > 0:
            return render_template("message.html", message="duplicate Details")
        query = {"truck_name": truck_name, "owner_name":owner_name, "email": email, "password": hashed_password,"phone":phone, "status":status,"locationId":ObjectId(locationId),"city":city,"state":state,"zipcode":zipcode,"address":address,"foodCategory":foodCategory}
        food_truck_collection.insert_one(query)
        return render_template("message.html", message="Food Truck registration successfully")



@app.route("/verify_food_truck")
def verify_food_truck():
    food_truck_id = request.args.get("food_truck_id")
    query1 = {"_id":ObjectId(food_truck_id)}
    query2 = {"$set":{"status":"Verified"}}
    food_truck_collection.update_one(query1, query2)
    return redirect("/view_food_trucks")


@app.route("/not_verify_food_truck")
def not_verify_food_truck():
    food_truck_id = request.args.get("food_truck_id")
    query1 = {"_id":ObjectId(food_truck_id)}
    query2 = {"$set":{"status":"Not Verified"}}
    food_truck_collection.update_one(query1, query2)
    return redirect("/view_food_trucks")


@app.route("/customer_login")
def customer_login():
    return render_template("customer_login.html")


@app.route("/customer_login_action", methods=['post'])
def customer_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    user = customer_collection.find_one({'email': email})
    if user and check_password_hash(user['password'], password):
        customer = customer_collection.find_one(query)
        session['customer_id'] = str(customer['_id'])
        session['role'] = 'customer'
        return redirect("/customer_home")
    else:
        return render_template("message.html", message="invalid login details")


@app.route("/customer_home")
def customer_home():
    return render_template("customer_home.html")


@app.route("/customer_registration")
def customer_registration ():
    return render_template("customer_registration.html")


@app.route("/customer_registration_action", methods=['post'])
def customer_registration_action():
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    email = request.form.get("email")
    address = request.form.get("address")
    password = request.form.get("password")
    city = request.form.get("city")
    zipcode = request.form.get("zipcode")
    state = request.form.get("state")
    phone = request.form.get("phone")
    hashed_password = generate_password_hash(password)

    query = {"email": email}
    count=customer_collection.count_documents(query)
    if count > 0:
        return render_template("message.html", message="duplicate email address")

    query={"first_name":first_name, "last_name":last_name, "email":email, "address":address, "password":hashed_password, "city":city, "zipcode":zipcode, "state":state,"phone":phone}
    customer_collection.insert_one(query)
    return render_template("message.html", message="customer registration successfully")


@app.route("/delivery_boy_home")
def delivery_boy_home():
    delivery_boy = delivery_boy_collection.find_one({"_id":ObjectId(session['delivery_boy_id'])})
    return render_template("delivery_boy_home.html",delivery_boy=delivery_boy)


@app.route("/delivery_boy_login")
def delivery_boy_login():
    return render_template("delivery_boy_login.html")


@app.route("/delivery_boy_login_action", methods=['post'])
def delivery_boy_login_action():
    email = request.form.get("email")
    password = request.form.get("password")

    query={"email":email, "password":password}
    count=delivery_boy_collection.count_documents(query)
    if count > 0:
        delivery_boy = delivery_boy_collection.find_one(query)
        if delivery_boy["status"] == "Verified":
            session['delivery_boy_id'] = str(delivery_boy['_id'])
            session['role'] = 'delivery_boy'
            return redirect ("/delivery_boy_home")
        else:
            return render_template("message.html", message="Your Account Is Not verified")
    else:
        return render_template("message.html", message="invalid login details")


@app.route("/delivery_boy_registration")
def delivery_boy_registration ():
    return render_template("delivery_boy_registration.html")


@app.route("/delivery_boy_registration_action", methods=['post'])
def delivery_boy_registration_action():
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    phone = request.form.get("phone")
    email = request.form.get("email")
    password = request.form.get("password")
    address = request.form.get("address")
    zipcode = request.form.get("zipcode")
    state = request.form.get("state")
    city = request.form.get("city")
    status = "Not Verified"
    # password2 = request.form.get("confirm_password")
    # if password != password2:
    #     return render_template("message.html", message="password and confirm password must be same")
    # hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    query = {"email": email}
    count = delivery_boy_collection.count_documents(query)
    if count > 0:
        return render_template("message.html", message="duplicate email address")

    query = {"first_name": first_name, "last_name": last_name, "phone":phone, "email": email, "password": password, "address":address,"zipcode":zipcode, "city":city,"state":state, "status": status,"account_status":"InActive"}
    delivery_boy_collection.insert_one(query)
    return render_template("message.html", message="Delivery Boy registration successfully")


@app.route("/view_delivery_boys")
def view_delivery_boys():
    query={}
    delivery_boys=delivery_boy_collection.find(query)
    delivery_boys=list(delivery_boys)
    return render_template("view_delivery_boys.html", delivery_boys=delivery_boys)




@app.route("/add_categories")
def add_categories():
    query = {}
    categories= category_collection.find(query)
    categories= list(categories)
    message2  =request.args.get("message2")
    if message2==None:
        message2=""
    return render_template("add_categories.html", categories=categories,message2=message2)


@app.route("/add_categories_action")
def add_categories_action():
    category_name=request.args.get("category_name")
    query={"category_name":category_name}
    count=category_collection.count_documents(query)
    if count > 0:
        return redirect("/add_categories?message2=Duplicate category name")
    query={"category_name":category_name}
    category_collection.insert_one(query)
    return redirect("/add_categories?message2=Category added successfully")


# @app.route("/edit_category_action")
# def edit_category_action():
#     category_id = request.args.get("category_id")
#     category_name = request.args.get("category_name")
#
#     if category_id and category_name:
#         query = {"_id": ObjectId(category_id)}
#         update = {"$set": {"category_name": category_name}}
#         category_collection.update_one(query, update)
#         return redirect("/add_categories?message2=Category updated successfully")
#     else:
#         return redirect("/add_category?message2=Invalid update details")


@app.route("/add_location")
def add_location():
    query = {}
    locations= locations_collection.find(query)
    locations= list(locations)
    message2 = request.args.get("message2")
    if message2==None:
        message2=""
    return render_template("add_location.html", locations=locations,message2=message2)


@app.route("/add_location_action")
def add_location_action():
    location_name = request.args.get("location_name")
    zipcode = request.args.get("zipcode")
    city = request.args.get("city")
    query = {"location_name":location_name}
    count = locations_collection.count_documents(query)
    if count > 0:
        return redirect("/add_location?message2=Duplicate category name")
    query={"location_name":location_name,"zipcode":zipcode,"city":city}
    locations_collection.insert_one(query)
    return redirect("/add_location?message2=Location added successfully")


@app.route("/view_food_trucks")
def view_food_trucks():
    query={}
    food_trucks =food_truck_collection.find(query)
    food_trucks=list(food_trucks)
    return render_template("view_food_trucks.html", food_trucks=food_trucks)



@app.route("/active_food_truck")
def active_food_truck():
    food_truck_id=request.args.get("food_truck_id")
    query1={"_id":ObjectId(food_truck_id)}
    query2={"$set":{"status":"Verified"}}
    food_truck_collection.update_one(query1, query2)
    return redirect("/view_food_trucks")


@app.route("/deactive_food_truck")
def deactive_food_truck():
    food_truck_id=request.args.get("food_truck_id")
    query1={"_id":ObjectId(food_truck_id)}
    query2={"$set":{"status":"Not Verified"}}
    food_truck_collection.update_one(query1, query2)
    return redirect("/view_food_trucks")


@app.route("/active_delivery_boy")
def active_delivery_boy():
    delivery_boy_id=request.args.get("delivery_boy_id")
    query1={"_id":ObjectId(delivery_boy_id)}
    query2={"$set":{"status":"Verified","account_status":'Active'}}
    delivery_boy_collection.update_one(query1, query2)
    return redirect("/view_delivery_boys")


@app.route("/deactive_delivery_boy")
def deactive_delivery_boy():
    delivery_boy_id=request.args.get("delivery_boy_id")
    query1={"_id":ObjectId(delivery_boy_id)}
    query2={"$set":{"status":"Not Verified","account_status":'InActive'}}
    delivery_boy_collection.update_one(query1, query2)
    return redirect("/view_delivery_boys")


@app.route("/add_food_items")
def add_food_items():
    food_items = food_items_collection.find({"food_truck_id":ObjectId(session['food_truck_id'])})

    return render_template("/add_food_items.html",food_items=food_items,get_category_by_category_id=get_category_by_category_id)


@app.route("/search_food_truck")
def search_food_truck():
    keyword = request.args.get("keyword")
    if keyword==None:
        keyword=""
    if keyword != "":
        keyword2 = re.compile(".*" + str(keyword) + ".*", re.IGNORECASE)
        query = {"$or":[{"truck_name": keyword2,"owner_name":keyword2}]}
    else:
        query={}
    food_trucks = food_truck_collection.find(query)
    return render_template("search_food_truck.html",food_trucks=food_trucks)

@app.route("/view_truck_timings")
def view_truck_timings():
    food_truck_id = request.args.get("food_truck_id")
    location_id = request.args.get("location_id")
    food_truck = food_truck_collection.find_one({"_id":ObjectId(food_truck_id)})
    locations = locations_collection.find()
    return render_template("view_truck_timings.html",food_truck=food_truck,food_truck_id=food_truck_id,get_location_by_location_id=get_location_by_location_id,locations=locations,location_id=location_id,str=str)


@app.route("/food_menu")
def food_menu():
    food_truck_id = request.args.get("food_truck_id")
    timing_id = request.args.get("timing_id")
    category_id = request.args.get("category_id")
    keyword = request.args.get("keyword")
    if category_id==None:
        category_id=""
    if keyword==None:
        keyword=""
    query = {}
    if category_id=="" and keyword=="":
        query={}
    elif category_id!="" and keyword=="":
        query = {"category_id":ObjectId(category_id)}
    elif category_id=="" and keyword!="":
        keyword2 = re.compile(".*" + str(keyword) + ".*", re.IGNORECASE)
        query = {"food_name": keyword2}
    elif category_id!="" and keyword!="":
        keyword2 = re.compile(".*" + str(keyword) + ".*", re.IGNORECASE)
        query = {"food_name": keyword2,"category_id":ObjectId(category_id)}
    food_items = food_items_collection.find(query)
    categories = category_collection.find()
    return render_template("food_menu.html",timing_id=timing_id,food_truck_id=food_truck_id,categories=categories,food_items=food_items,get_category_by_category_id=get_category_by_category_id)

def get_category_by_category_id(categoryId):
    category = category_collection.find_one({"_id":ObjectId(categoryId)})
    return category

# @app.route("/truckTimings")
# def truckTimings():
#     food_truck = food_truck_collection.find_one({"_id":ObjectId(session['food_truck_id'])})
#     return render_template("truckTimings.html",food_truck=food_truck)
#
# @app.route("/addTimingsAction",methods=['post'])
# def addTimingsAction():
#     day = request.form.get("day")
#     from_time = request.form.get("from_time")
#     to_time = request.form.get("to_time")
#     food_truck_id = session['food_truck_id']
#     timings = {
#         "day":day,
#         "from_time":from_time,
#         "to_time":to_time
#     }
#     food_truck_collection.update_one(
#         {"_id": ObjectId(food_truck_id)},
#         {"$push": {"timings": timings}}
#     )
#     return render_template("update_timings.html",message="Timings Added")
#

@app.route("/truckTimings")
def truckTimings():
    food_truck = food_truck_collection.find_one({"_id": ObjectId(session['food_truck_id'])})
    locations = locations_collection.find()
    return render_template("truckTimings.html", food_truck=food_truck,locations=locations,get_location_by_location_id=get_location_by_location_id)



from flask import request, session, redirect, render_template
from bson import ObjectId
import datetime

@app.route("/addTimingsAction", methods=['POST'])
def addTimingsAction():
    day = request.form.get("day")
    timing_id = request.form.get("timing_id")
    from_time = request.form.get("from_time")
    to_time = request.form.get("to_time")
    food_truck_id = session['food_truck_id']
    location_id = request.form.get("location_id")

    from_time = datetime.datetime.strptime(from_time, "%H:%M")
    to_time = datetime.datetime.strptime(to_time, "%H:%M")
    food_truck = food_truck_collection.find_one({"_id": ObjectId(food_truck_id)})
    for existing in food_truck.get("timings", []):
        if existing["day"] == day and str(location_id)==str(existing['location_id']):
            return render_template("message2.html", message2=f"Timing for {day} already exists.")

    # for existing in food_truck.get("timings", []):
    #     if existing["day"] == day:
    #         existing_from = existing["from_time"]
    #         existing_to = existing["to_time"]
    #         if isinstance(existing_from, str):
    #             existing_from = datetime.datetime.strptime(existing_from, "%Y-%m-%d %H:%M:%S")
    #         if isinstance(existing_to, str):
    #             existing_to = datetime.datetime.strptime(existing_to, "%Y-%m-%d %H:%M:%S")
    #         if (from_time < existing_to and to_time > existing_from):
    #             return render_template("message2.html",message2="Time slot conflict on " + day + " with existing slot.")

    timings = {
        "timing_id":ObjectId(timing_id),
        "day": day,
        "from_time": from_time,
        "to_time": to_time,
        "location_id":ObjectId(location_id)
    }

    food_truck_collection.update_one(
        {"_id": ObjectId(food_truck_id)},
        {"$push": {"timings": timings}}
    )

    return redirect("/truckTimings")



@app.route("/editTimings")
def editTimings():
    timing_id = request.args.get("timing_id")
    food_truck_id = request.args.get("food_truck_id")
    food_truck = food_truck_collection.find_one({
        "timings": {
            "$elemMatch": { "timing_id": ObjectId(timing_id) }
        }
    })
    timing = next((t for t in food_truck['timings']
    if str(t['timing_id']) == timing_id), None)

    return render_template( "editTimings.html",str=str, food_truck=food_truck,timing=timing,timing_id=timing_id,get_from_time_str=get_from_time_str,food_truck_id=food_truck_id)


@app.route("/editTimingsAction", methods=["POST"])
def editTimingsAction():
    timing_id = request.form.get("timing_id")
    new_day = request.form.get("day")
    from_time_str = request.form.get("from_time")
    to_time_str = request.form.get("to_time")

    # Combine with dummy date and convert to datetime
    from_time = datetime.datetime.strptime(from_time_str, "%H:%M")
    to_time = datetime.datetime.strptime(to_time_str, "%H:%M")

    food_truck_collection.update_one(
        {"timings.timing_id": ObjectId(timing_id)},
        {
            "$set": {
                "timings.$.day": new_day,
                "timings.$.from_time": from_time,
                "timings.$.to_time": to_time
            }
        }
    )

    return redirect("/truckTimings")



def get_from_time_str(from_time):
    from_time = from_time.strftime("%H:%M")
    return from_time

@app.route("/add_food_item")
def add_food_item():
    categories = category_collection.find()
    return render_template("add_food_item.html",categories=categories)




@app.route("/add_food_items_action", methods=['POST'])
def add_food_items_action():
    category_id = request.form.get("category_id")
    food_truck_id = session['food_truck_id']
    food_name = request.form.get("title")
    price = request.form.get("price")
    description = request.form.get("description")
    picture = request.files.get("picture")
    path = pictures_path + "/" + picture.filename
    # units = request.form.get("units")
    picture.save(path)
    query = {"food_name": food_name,"picture": picture.filename,"price": price,"description": description,"food_truck_id": ObjectId(food_truck_id),"category_id": ObjectId(category_id)}
    food_items_collection.insert_one(query)
    return redirect("/add_food_items")




@app.route("/add_to_cart", methods=['POST'])
def add_to_cart():
    quantity = request.form.get("quantity")
    price  = request.form.get("price")
    timing_id = request.form.get("timing_id")

    food_item_id = request.form.get("food_item_id")
    menu = food_items_collection.find_one({'_id': ObjectId(food_item_id)})
    food_truck_id = menu['food_truck_id']
    customer_id = session['customer_id']

    query = {"customer_id": ObjectId(customer_id), "status": "Cart", "food_truck_id": ObjectId(food_truck_id)}
    count = food_orders_collections.count_documents(query)
    if count == 0:
        result = food_orders_collections.insert_one({"customer_id": ObjectId(customer_id),"status": "Cart","date": datetime.datetime.now(),"food_truck_id": ObjectId(food_truck_id),"timing_id":ObjectId(timing_id)})
        order_id = result.inserted_id
    else:
        orders = food_orders_collections.find_one(query)
        order_id = orders['_id']

    count = food_orders_collections.count_documents({"order_items.food_item_id": ObjectId(food_item_id), "_id": ObjectId(order_id)})
    if count == 0:
        order_item = {"food_item_id": ObjectId(food_item_id), "quantity": int(quantity)}
        food_orders_collections.update_one({"_id": ObjectId(order_id)}, {"$push": {"order_items": order_item}})
        return render_template("message2.html",message2="Item Added to cart")
    else:
        query = {"_id": order_id, "order_items.food_item_id": ObjectId(food_item_id)}
        query2 = {"$inc": {"order_items.$.quantity": int(quantity)}}
        food_orders_collections.update_one(query, query2)
        return render_template("message2.html", message2="Item Updated in cart")


@app.route("/view_orders")
def view_orders():
    status = request.args.get("status")
    query = {}
    if session['role'] == 'customer':
        customer_id = session['customer_id']
        if status == "cart":
            query = {"status": 'Cart', "customer_id": ObjectId(customer_id)}
        elif status == "ordered":
            query = {"$or": [{"status": 'Preparing'}, {"status": 'Ordered'}, {"status": 'DeliveryBoy Assigned'},
                             {"status": 'Prepared'}, {"status": 'Dispatched'}, {"status": 'Accepted by Delivery Boy'}],
                     "customer_id": ObjectId(customer_id)}
        elif status == 'history':
            query = {"$or": [{"status": 'Delivered'}, {"status": 'Cancelled'}, {"status": 'Refunded'}],
                     "customer_id": ObjectId(customer_id)}
    elif session['role']=='food_truck':
        if status == "ordered":
            query = {"$or": [{"status": 'Preparing'}, {"status": 'Ordered'}, {"status": 'DeliveryBoy Assigned'},
                             {"status": 'Prepared'}, {"status": 'Dispatched'}, {"status": 'Accepted by Delivery Boy'}],
                     "food_truck_id": ObjectId(session['food_truck_id'])}
        elif status=="history":
            query = {"$or": [{"status": 'Delivered'}, {"status": 'Cancelled'}, {"status": 'Refunded'}],
                     "food_truck_id": ObjectId(session['food_truck_id'])}
    elif session['role'] == 'delivery_boy':
        delivery_boy_id = session['delivery_boy_id']
        if status == 'assigned':
            query = {"$or": [{"status": 'Dispatched'}, {"status": 'DeliveryBoy Assigned'}], "delivery_boy_id": ObjectId(delivery_boy_id)}
        elif status == 'history':
            query = {"$or": [{"status": 'Delivered'}, {"status": 'Cancelled'}], "delivery_boy_id": ObjectId(delivery_boy_id)}
    orders = list(food_orders_collections.find(query))
    delivery_boys = delivery_boy_collection.find()
    return render_template("view_orders.html",get_time_format=get_time_format,delivery_boys=delivery_boys,get_location_by_location_id=get_location_by_location_id,orders=orders,get_customer_by_customer_id=get_customer_by_customer_id,get_food_item_by_food_item_id=get_food_item_by_food_item_id,float=float,get_truck_timings_by_food_truck_id=get_truck_timings_by_food_truck_id)

def get_customer_by_customer_id(customer_id):
    customer = customer_collection.find_one({"_id":ObjectId(customer_id)})
    return customer



def get_food_item_by_food_item_id(menu_id):
    query = {"_id": ObjectId(menu_id)}
    menu = food_items_collection.find_one(query)
    return menu


def get_truck_timings_by_food_truck_id(food_truck_id):
    food_truck  = food_truck_collection.find_one({'_id':ObjectId(food_truck_id)})
    return food_truck

def get_location_by_location_id(location_id):
    location = locations_collection.find_one({"_id":ObjectId(location_id)})
    return location

@app.route("/order_now",methods=['post'])
def order_now():
    order_id = request.form.get("order_id")
    food_truck_id = request.form.get("food_truck_id")
    total_price = request.form.get("total_price")
    order_type = request.form.get("order_type")
    timing_id = request.form.get("timing_id")
    return render_template("order_now.html",timing_id=timing_id,order_type=order_type,order_id=order_id,total_price=total_price)




@app.route("/order_now_action", methods=['POST'])
def order_now_action():
    import datetime

    timing_id = request.form.get("timing_id")
    pick_up_time_str = request.form.get("pick_up_time")
    order_id = request.form.get('order_id')
    customer_id = session['customer_id']
    order_type = request.form.get("order_type")
    total_price = request.form.get('total_price')
    payment_method = request.form.get('payment_method')
    card_holder_name = request.form.get('card_holder_name')
    card_number = request.form.get('card_number')
    cvv = request.form.get('cvv')
    expiry_date = request.form.get('expiry_date')

    # Validate pickup time if provided
    if pick_up_time_str:
        try:
            pick_up_time_obj = datetime.datetime.strptime(pick_up_time_str, "%H:%M").time()
        except ValueError:
            return render_template("message2.html", message2="Invalid pickup time format.")

        # Get food truck timing
        food_truck = food_truck_collection.find_one({"timings.timing_id": ObjectId(timing_id)})
        if not food_truck:
            return render_template("message2.html", message2="Invalid food truck timing selected.")

        # Find matched timing
        matched_timing = None
        for timing in food_truck['timings']:
            if str(timing['timing_id']) == str(timing_id):
                matched_timing = timing
                break

        if not matched_timing:
            return render_template("message2.html", message2="Timing not found for the selected truck.")

        from_time_raw = matched_timing['from_time']
        to_time_raw = matched_timing['to_time']

        # Convert from_time
        if isinstance(from_time_raw, str):
            from_time = datetime.datetime.strptime(from_time_raw, "%H:%M").time()
        elif isinstance(from_time_raw, datetime.datetime):
            from_time = from_time_raw.time()
        elif isinstance(from_time_raw, datetime.time):
            from_time = from_time_raw
        else:
            return render_template("message2.html", message2="Invalid from_time format in database.")

        # Convert to_time
        if isinstance(to_time_raw, str):
            to_time = datetime.datetime.strptime(to_time_raw, "%H:%M").time()
        elif isinstance(to_time_raw, datetime.datetime):
            to_time = to_time_raw.time()
        elif isinstance(to_time_raw, datetime.time):
            to_time = to_time_raw
        else:
            return render_template("message2.html", message2="Invalid to_time format in database.")

        # Convert all to datetime for comparison
        pick_up_time_dt = datetime.datetime.combine(datetime.date.today(), pick_up_time_obj)
        from_time_dt = datetime.datetime.combine(datetime.date.today(), from_time)
        to_time_dt = datetime.datetime.combine(datetime.date.today(), to_time)

        if not (from_time_dt <= pick_up_time_dt <= to_time_dt):
            return render_template(
                "message2.html",
                message2=f"Pickup time must be between {from_time_dt.strftime('%I:%M %p')} and {to_time_dt.strftime('%I:%M %p')}."
            )

    # Update food order
    update_fields = {
        "status": "Ordered",
        "order_type": order_type
    }
    if pick_up_time_str:
        update_fields["pick_up_time"] = pick_up_time_str

    food_orders_collections.update_one({"_id": ObjectId(order_id)}, {"$set": update_fields})

    # Insert payment
    payment_date = datetime.datetime.now()
    payments = {
        "card_holder_name": card_holder_name,
        "card_number": card_number,
        "payment_date": payment_date,
        "amount": total_price,
        "card_type": payment_method,
        "cvv": cvv,
        "expiry_date": expiry_date,
        "status": "Payment Successful",
        "food_order_id": ObjectId(order_id),
        "customer_id": ObjectId(customer_id)
    }

    payments_collection.insert_one(payments)

    return render_template("message2.html", message2="Order Placed")


@app.route("/view_payments")
def view_payments():
    order_id = request.args.get("order_id")
    payments= payments_collection.find({"food_order_id":ObjectId(order_id)})
    return render_template("view_payments.html",payments=payments)

@app.route("/setOrderStatus",methods=['post'])
def setOrderStatus():
    order_id = request.form.get("order_id")
    status  = request.form.get("status")
    query = {"$set":{"status":status}}
    food_orders_collections.update_one({"_id":ObjectId(order_id)},query)
    return render_template("message2.html", message2="Order "+str(status)+"")

@app.route("/assignDeliveryBoy",methods=['post'])
def assignDeliveryBoy():
    delivery_boy_id = request.form.get("delivery_boy_id")
    order_id = request.form.get('order_id')
    status = request.form.get("status")
    query = {"$set":{"status":status,"delivery_boy_id":ObjectId(delivery_boy_id)}}

    food_orders_collections.update_one({"_id":ObjectId(order_id)},query)
    delivery_boy_collection.update_one({"_id":ObjectId(delivery_boy_id)},{"$set":{'account_status':'InActive'}})

    return render_template("message2.html",message2="DeliveryBoy Assigned")

@app.route("/dispatchToCustomer",methods=['post'])
def dispatchToCustomer():
    order_id = request.form.get('order_id')
    order = food_orders_collections.find_one({"_id":ObjectId(order_id)})
    delivery_boy_id = order['delivery_boy_id']

    status = request.form.get("status")
    query = {"$set": {"status": "Delivered"}}
    food_orders_collections.update_one({"_id": ObjectId(order_id)}, query)
    delivery_boy_collection.update_one({"_id":ObjectId(delivery_boy_id)},{"$set":{"account_status":'Active'}})
    return render_template("message2.html",message2="Order Dispatch To Customer")


@app.route("/edit_location")
def edit_location():
    location_id = request.args.get("location_id")
    location = locations_collection.find_one({"_id":ObjectId(location_id)})
    return render_template("edit_location.html",location=location,location_id=location_id)

@app.route("/edit_location_action")
def edit_location_action():
    location_id = request.args.get("location_id")
    location_name = request.args.get("location_name")
    city = request.args.get("city")
    query={"$set":{"location_name":location_name,"city":city}}
    locations_collection.update_one({"_id":ObjectId(location_id)},query)
    return redirect("/add_location")

@app.route("/edit_category")
def edit_category():
    category_id = request.args.get("category_id")
    category = category_collection.find_one({"_id":ObjectId(category_id)})
    return render_template("edit_category.html",category=category,category_id=category_id)

@app.route("/edit_category_action")
def edit_category_action():
    category_id = request.args.get("category_id")
    category_name = request.args.get("category_name")
    query={"$set":{"category_name":category_name}}
    category_collection.update_one({"_id":ObjectId(category_id)},query)
    return redirect("/add_categories")

@app.route("/remove_from_cart")
def remove_from_cart():
    order_id = request.args.get("order_id")
    food_item_id = request.args.get("food_item_id")
    food_orders_collections.update_one({"_id": ObjectId(order_id)},{"$pull": {"order_items": {"food_item_id": ObjectId(food_item_id)}}})
    order = food_orders_collections.find_one({"_id": ObjectId(order_id)})
    if not order['order_items']:
        food_orders_collections.delete_one({"_id": ObjectId(order_id)})
    return redirect("/view_orders?status=cart")



@app.route("/cancelOrder",methods=['post'])
def cancelOrder():
    order_id =  request.form.get("order_id")
    status = request.form.get("status")
    query = {"$set":{"status":status}}
    food_orders_collections.update_one({'_id':ObjectId(order_id)},query)
    payment = payments_collection.find_one({'food_order_id':ObjectId(order_id)})
    card_holder_name = payment['card_holder_name']
    card_number= payment['card_number']
    payment_date = datetime.datetime.now()
    amount = payment['amount']
    card_type = payment['card_type']
    cvv  = payment['cvv']
    expiry_date= payment['expiry_date']
    status = "Amount Refunded"
    customer_id = payment['customer_id']
    payments_collection.insert_one({"card_holder_name":card_holder_name,"card_number":card_number,"payment_date":payment_date,"amount":amount,"card_type":card_type,"cvv":cvv,"expiry_date":expiry_date,"status":status,"customer_id":ObjectId(customer_id),"food_order_id":ObjectId(order_id)})
    return redirect("/view_orders?status=history")

@app.route("/delete_category")
def delete_category():
    category_id = request.args.get("category_id")
    category_collection.delete_one({'_id':ObjectId(category_id)})
    return redirect("/add_categories")


@app.route("/delete_location")
def delete_location():
    location_id = request.args.get("location_id")
    locations_collection.delete_one({'_id':ObjectId(location_id)})
    return redirect("/add_location")

def get_time_format(time):
    time = datetime.datetime.strptime(time,"%H:%M")
    return time


@app.route("/delivery_boy_status")
def delivery_boy_status():
    delivery_boy_id = request.args.get("delivery_boy_id")
    delivery_boy = delivery_boy_collection.find_one({"_id":ObjectId(delivery_boy_id)})
    if delivery_boy['account_status']=='InActive':
        query = {"$set":{"account_status":'Active'}}
        delivery_boy_collection.update_one({"_id":ObjectId(delivery_boy_id)},query)
    else:
        query = {"$set": {"account_status": 'InActive'}}
        delivery_boy_collection.update_one({"_id": ObjectId(delivery_boy_id)}, query)
    return redirect("/delivery_boy_home")

@app.route("/modify_truck")
def modify_truck():
    food_truck_id =  request.args.get("food_truck_id")
    food_truck = food_truck_collection.find_one({"_id":ObjectId(food_truck_id)})
    return render_template("modify_truck.html",food_truck=food_truck,food_truck_id=food_truck_id)

@app.route("/edit_food_truck_action",methods=['post'])
def edit_food_truck_action():
    food_truck_id = request.form.get("food_truck_id")
    truck_name = request.form.get("truck_name")
    owner_name = request.form.get("owner_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    city = request.form.get("city")
    zipcode = request.form.get("zipcode")
    state = request.form.get("state")
    foodCategory = request.form.get("foodCategory")

    query = {"$set":{"truck_name": truck_name, "owner_name": owner_name, "email": email,
             "phone": phone,  "city": city, "state": state,
             "zipcode": zipcode, "foodCategory": foodCategory}}
    food_truck_collection.update_one({"_id":ObjectId(food_truck_id)},query)
    return render_template("message2.html", message2="Food Truck Modifed successfully")

app.run(debug=True)
