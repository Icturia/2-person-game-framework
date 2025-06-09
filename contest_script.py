from subprocess import Popen, PIPE, STDOUT
import sys, time

server = 'python server_contest.py'
clientTemplate = ['python ', "Template"]
clientD1 = ['python clientDifficulty1.py', "D1"]
clientD2 = ['python clientDifficulty2.py', "D2"]
clientD3 = ['python clientDifficulty3.py', "D3"]


players = [clientTemplate, clientTemplate]

logName = "C1-" + players[0][1] + "-" + players[1][1] + ".txt"

logName1 = "C1-" + players[0][1] + "-" + players[1][1] + ".txt"
logName2 = "C1-" + players[1][1] + "-" + players[0][1] + ".txt"

server1 = server + ' ' + logName1
server2 = server + ' ' + logName2
commands = [server, players[0][0], players[1][0]]

sprocess = Popen(server1, shell=True)

time.sleep(5)
c1process = Popen(commands[1], shell=True)
time.sleep(15)

c2process = Popen(commands[2], shell=True)
sprocess.wait()
print("returncode " + str(sprocess.returncode))
c1process.kill()
c2process.kill()
print("----------------------------------------------------------")

sprocess = Popen(server2, shell=True)
time.sleep(5)
c1process = Popen(commands[2], shell=True)
time.sleep(15)
c2process = Popen(commands[1], shell=True)
sprocess.wait()
print("returncode " + str(sprocess.returncode))
c1process.kill()
c2process.kill()
