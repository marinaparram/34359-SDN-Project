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

import java.util.Set;

import org.onosproject.net.HostId;

public interface AuthService {

    /**
     * InnerAuthService
     */
    enum InnerAuthService {     // Results from an authentication request
        AUTHENTICATED,
        ALREADY_AUTHENTICATED,
        HOST_NOT_FOUND
        
    }

    AuthResult authenticate(HostId hostId);

    boolean logout(HostId hostId);

    Set<HostId> getAuthenticatedHosts();

}