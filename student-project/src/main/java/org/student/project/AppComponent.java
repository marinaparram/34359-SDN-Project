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

import org.onosproject.cfg.ComponentConfigService;
import org.osgi.service.component.ComponentContext;
import org.osgi.service.component.annotations.Activate;
import org.osgi.service.component.annotations.Component;
import org.osgi.service.component.annotations.Deactivate;
import org.osgi.service.component.annotations.Modified;
import org.osgi.service.component.annotations.Reference;
import org.osgi.service.component.annotations.ReferenceCardinality;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import org.onosproject.core.ApplicationId;
import org.onosproject.core.CoreService;
import org.onosproject.net.HostId;
import org.onosproject.net.flow.DefaultTrafficSelector;
import org.onosproject.net.flow.DefaultTrafficTreatment;
import org.onosproject.net.host.HostService;
import org.onosproject.net.intent.IntentService;
import org.onosproject.net.intent.HostToHostIntent;
import org.onosproject.net.intent.Intent;
import org.onosproject.net.intent.Key;

import java.util.Dictionary;
import java.util.Properties;
import java.util.Collections;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

import static org.onlab.util.Tools.get;

/**
 * Skeletal ONOS application component.
 */
@Component(immediate = true,
           service = {AuthService.class})

public class AppComponent implements AuthService {

    private static final String APP_NAME = "org.student.project";

    private final Logger log = LoggerFactory.getLogger(getClass());


    // ONOS Service inyection
    @Reference(cardinality = ReferenceCardinality.MANDATORY)
    protected CoreService coreService;
 
    @Reference(cardinality = ReferenceCardinality.MANDATORY)
    protected HostService hostService;
 
    @Reference(cardinality = ReferenceCardinality.MANDATORY)
    protected IntentService intentService;
 
    private ApplicationId appId;



    private final Set<HostId> authenticatedHosts = ConcurrentHashMap.newKeySet();
    





    @Activate
    protected void activate() {
        appId = coreService.registerApplication(APP_NAME);
        for (Intent intent:intentService.getIntents()){
            if (appId.equals((intent.appId()))){
                intentService.withdraw(intent);
            }
        }
        log.info("App org.student.project started: appId={} (id {}), ONOS knows {} hosts and {} intents", appId.name(), appId.id(),
            hostService.getHostCount(), intentService.getIntentCount());
    }

    @Deactivate
    protected void deactivate() {
        for (Intent intent:intentService.getIntents()){
            if (appId.equals((intent.appId()))){
                intentService.withdraw(intent);
            }
        }
        authenticatedHosts.clear();
        log.info("App org.student.project stopped");
    }







    @Override
    public AuthResult authenticate(HostId hostId) {
        if (hostService.getHost(hostId) == null) {  // Host not known
            log.warn("Authentication rejected: ONOS does not know host {}", hostId);
            return AuthResult.HOST_NOT_FOUND;
        }
        if (!authenticatedHosts.add(hostId)) {      // Host already autenticated: authenticatedHosts.add returns False if the host was already in the set (if not, it is added)
            log.info("Authentication rejected: Host {} was already authenticated", hostId);
            return AuthResult.ALREADY_AUTHENTICATED;
        }

        int intentsCreated = 0;
        for (HostId host : authenticatedHosts){     // Authenticated host -> intents creation
            if (!host.equals(hostId)){
                connect(hostId, host);
                intentsCreated++;
            }
        }

        log.info("Authentication successful: host {} authenticated, {} intents created. Authenticated hosts now: {}", hostId, intentsCreated, authenticatedHosts);
        return AuthResult.AUTHENTICATED;
    }

    @Override
    public boolean logout(HostId hostId) {
        if (hostService.getHost(hostId) == null) {  // Host not known
            log.warn("Logout rejected: ONOS does not know host {}", hostId);
            return false;
        }
        if (!authenticatedHosts.remove(hostId)){    // Host not autenticated: authenticatedHosts.remove returns False if the host was not in the set (if it is, it is removed)
            log.info("Logout rejected: host {} was not authenticated", hostId);
            return false;
        }

        int intentsRemoved = 0;
        for (HostId host : authenticatedHosts) {    //Removal of intents associated to the host
            Intent intent = intentService.getIntent(intentKey(hostId, host));
            if (intent != null) {
                intentService.withdraw(intent);
                intentsRemoved++;
            }
        }

        log.info("Logout successful: host {} isolated, {} intent(s) withdrawn. Authenticated hosts now: {}", hostId, intentsRemoved, authenticatedHosts);
        return true;
    }


    @Override
    public Set<HostId> getAuthenticatedHosts() {
        return Collections.unmodifiableSet(authenticatedHosts);
    }





    private void connect(HostId one, HostId two) {
        HostToHostIntent intent = HostToHostIntent.builder()
                .appId(appId)
                .key(intentKey(one, two))
                .one(one)
                .two(two)
                .selector(DefaultTrafficSelector.emptySelector())
                .treatment(DefaultTrafficTreatment.emptyTreatment())
                .build();
        intentService.submit(intent);
        log.info("Intent submitted: {} <-> {} (key {})", one, two, intent.key());
    }

    private Key intentKey(HostId one, HostId two) {     // key saved in host order so that (a,b) and (b,a) hosts have the same key
        String first = one.toString();
        String second = two.toString();

        if (first.compareTo(second) > 0){
            String orderChange = first;
            first = second;
            second = orderChange;
        }
        return Key.of(first + second, appId);
    }

}
