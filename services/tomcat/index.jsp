<%@ page import="java.util.*, java.io.*" %>
<%
    // Get or create session
    HttpSession sess = request.getSession(true);

    // Store persistent counter
    Integer counter = (Integer) sess.getAttribute("counter");
    if (counter == null) {
        counter = 1;
    } else {
        counter++;
    }
    sess.setAttribute("counter", counter);

    // Store creation timestamp
    Date created = (Date) sess.getAttribute("created");
    if (created == null) {
        created = new Date();
        sess.setAttribute("created", created);
    }

    // Show session persistence directory info
    String sessionDir = application.getRealPath("/") + "../../work/Catalina/localhost/";
%>

<html>
<head>
    <title>Persistent Session Verification</title>
</head>
<body>

<h2>Tomcat Persistent Session Test</h2>

<table border="1" cellpadding="5">

<tr>
<td>Session ID</td>
<td><%= sess.getId() %></td>
</tr>

<tr>
<td>Counter</td>
<td><%= counter %></td>
</tr>

<tr>
<td>Created</td>
<td><%= created %></td>
</tr>

<tr>
<td>Last Accessed</td>
<td><%= new Date(sess.getLastAccessedTime()) %></td>
</tr>

<tr>
<td>Session Directory</td>
<td><%= sessionDir %></td>
</tr>

<tr>
<td>Session Is New</td>
<td><%= sess.isNew() %></td>
</tr>

</table>

<br>
Refresh page to increment counter.<br>
Restart Tomcat to verify persistence.<br>

</body>
</html>
