/*
 * Copyright 2026-present Open Networking Foundation
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
package org.student.project;

import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import org.onosproject.rest.AbstractWebResource;
import org.onlab.packet.MacAddress;
import org.onosproject.net.HostId;

import javax.ws.rs.DELETE;
import javax.ws.rs.GET;
import javax.ws.rs.Path;
import javax.ws.rs.core.Response;
import javax.ws.rs.POST;
import javax.ws.rs.PathParam;
import javax.ws.rs.Produces;
import javax.ws.rs.core.MediaType;


@Path("hosts")
public class AppWebResource extends AbstractWebResource {

    // Lists the authenticated hosts
    @GET
    @Produces(MediaType.APPLICATION_JSON)
    public Response getAuthenticatedHosts() {
        ObjectNode root = mapper().createObjectNode();
        ArrayNode hosts = root.putArray("authenticatedHosts");
        for (HostId hostId : get(AuthService.class).getAuthenticatedHosts()) {
            hosts.add(hostId.toString());
        }
        return ok(root).build();
    }



 
    // Authenticates a host. Called by the web application after checking the credentials
    @POST
    @Path("{mac}")
    @Produces(MediaType.APPLICATION_JSON)
    public Response authenticate(@PathParam("mac") String mac) {
        HostId hostId = toHostId(mac);      // correct formating of the MAC for ONOS
        if (hostId == null) {               // exception handling -> when the input MAC is not valid or incorrect
            return invalidMac(mac);
        }


        AuthService.AuthResult result = get(AuthService.class).authenticate(hostId);

        
        ObjectNode node = mapper().createObjectNode()
                .put("host", hostId.toString())
                .put("result", result.name());
 
        switch (result) {
            case AUTHENTICATED:
                node.put("message", "Host authenticated");
                return ok(node).build();
            case ALREADY_AUTHENTICATED:
                node.put("message", "Host was already authenticated");
                return ok(node).build();
            case HOST_NOT_FOUND:
            default:
                node.put("message", "ONOS does not know this host");
                return Response.status(Response.Status.NOT_FOUND).entity(node).build();
        }
    }



    // Locks out a host. Called by the web application after checking the credentials
    @DELETE
    @Path("{mac}")
    @Produces(MediaType.APPLICATION_JSON)
    public Response logout(@PathParam("mac") String mac) {
        HostId hostId = toHostId(mac);
        if (hostId == null) {
            return invalidMac(mac);
        }
 
        boolean loggedOut = get(AuthService.class).logout(hostId);
 
        ObjectNode node = mapper().createObjectNode()
                .put("host", hostId.toString());
        if (loggedOut) {
            node.put("result", "LOGGED_OUT")
                .put("message", "Host logged out and isolated");
            return ok(node).build();
        }
        node.put("result", "NOT_AUTHENTICATED")
            .put("message", "Host was not authenticated");
        return Response.status(Response.Status.NOT_FOUND).entity(node).build();
    }



    private HostId toHostId(String mac) {   // transforms the MAC format from the URL to the ONOS hostID format
        try {
            return HostId.hostId(MacAddress.valueOf(mac));
        } catch (IllegalArgumentException e) {
            return null;        // for invalid MAC
        }
    }
 
    private Response invalidMac(String mac) {
        ObjectNode error = mapper().createObjectNode()
                .put("host", mac)
                .put("result", "INVALID_MAC")
                .put("message", "Not a valid MAC address");
        return Response.status(Response.Status.BAD_REQUEST).entity(error).build();
    }

}
