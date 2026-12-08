from tasks_app.serializers import *
from client_app.serializers import *
client = Client.objects.last() #id=4
# client = Client.objects.get(id=3)
Token.objects.get_or_create(user = client)
{
    "password":"password", 
    "email":"av@gmail.com"
}
print(
    ClientSerializer(client).data
)
# print(
#     TaskSerializer(client.tasks.all(), many=True).data #ownership
# )

# task_data = [
#     {
#         'title':"Get Some Sleep",
#         'client': client.id # 4
#     },
#     {
#         'title':"Code Some More",
#         'client': client.id # 4
#     },
#     {
#         'title':"Eat Some Food",
#         'client': client.id # 4
#     },
# ]

# for task in task_data:
#     ser = TaskSerializer(data=task)
#     if ser.is_valid():
#         ser.save()
#         print(ser.data)
#     else:
#         print(ser.errors)
    
# #set_password() <> HASHING INTO THE DB
# client_data = {
#     "password":"redo", 
#     "email":"francisco@email.com"
# }
# client = Client.objects.last()
# # print(ClientSerializer(client).data)

# ser = ClientSerializer(client, data=client_data, partial=True)
# if ser.is_valid():
#     ser.save()
#     print(ser.data)
# else:
#     print(ser.errors)
