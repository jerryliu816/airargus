/**
 * Service Worker for Tello Drone Dashboard PWA
 * Provides offline capabilities and caching
 */

const CACHE_NAME = 'tello-dashboard-v1.0.0';
const urlsToCache = [
  '/',
  '/static/css/main.css',
  '/static/js/controls.js',
  '/static/js/keyboard.js',
  '/static/js/touch.js',
  '/static/js/video.js',
  '/static/manifest.json'
];

// Install event - cache resources
self.addEventListener('install', function(event) {
  console.log('Service Worker: Install event');
  
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(function(cache) {
        console.log('Service Worker: Caching app shell');
        return cache.addAll(urlsToCache);
      })
      .catch(function(error) {
        console.error('Service Worker: Cache failed:', error);
      })
  );
});

// Activate event - clean up old caches
self.addEventListener('activate', function(event) {
  console.log('Service Worker: Activate event');
  
  event.waitUntil(
    caches.keys().then(function(cacheNames) {
      return Promise.all(
        cacheNames.map(function(cacheName) {
          if (cacheName !== CACHE_NAME) {
            console.log('Service Worker: Deleting old cache:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});

// Fetch event - serve from cache with network fallback
self.addEventListener('fetch', function(event) {
  // Skip non-GET requests
  if (event.request.method !== 'GET') {
    return;
  }
  
  // Skip WebSocket and video stream requests
  if (event.request.url.includes('/ws/') || 
      event.request.url.includes('/video/') ||
      event.request.url.includes('/api/')) {
    return;
  }
  
  event.respondWith(
    caches.match(event.request)
      .then(function(response) {
        // Return cached version or fetch from network
        if (response) {
          console.log('Service Worker: Serving from cache:', event.request.url);
          return response;
        }
        
        console.log('Service Worker: Fetching from network:', event.request.url);
        return fetch(event.request).then(function(response) {
          // Don't cache if not a valid response
          if (!response || response.status !== 200 || response.type !== 'basic') {
            return response;
          }
          
          // Clone response for caching
          const responseToCache = response.clone();
          
          caches.open(CACHE_NAME)
            .then(function(cache) {
              cache.put(event.request, responseToCache);
            });
          
          return response;
        });
      })
      .catch(function(error) {
        console.error('Service Worker: Fetch failed:', error);
        
        // Return offline page for navigation requests
        if (event.request.mode === 'navigate') {
          return caches.match('/');
        }
      })
  );
});

// Background sync for offline actions (future feature)
self.addEventListener('sync', function(event) {
  console.log('Service Worker: Background sync:', event.tag);
  
  if (event.tag === 'drone-command') {
    event.waitUntil(
      // Handle offline drone commands when back online
      handleOfflineCommands()
    );
  }
});

// Push notifications (future feature)
self.addEventListener('push', function(event) {
  console.log('Service Worker: Push message received');
  
  if (event.data) {
    const data = event.data.json();
    
    const options = {
      body: data.body || 'Tello Dashboard notification',
      icon: '/static/icon-192.png',
      badge: '/static/icon-72.png',
      tag: 'tello-notification',
      vibrate: [200, 100, 200],
      actions: [
        {
          action: 'view',
          title: 'View Dashboard'
        },
        {
          action: 'dismiss',
          title: 'Dismiss'
        }
      ]
    };
    
    event.waitUntil(
      self.registration.showNotification(data.title || 'Tello Dashboard', options)
    );
  }
});

// Notification click handler
self.addEventListener('notificationclick', function(event) {
  console.log('Service Worker: Notification clicked');
  
  event.notification.close();
  
  if (event.action === 'view') {
    event.waitUntil(
      clients.openWindow('/')
    );
  }
});

// Helper function for offline command handling
async function handleOfflineCommands() {
  try {
    // Get offline commands from IndexedDB (future implementation)
    console.log('Service Worker: Handling offline commands');
    
    // This would sync any commands that were queued while offline
    // For now, just log that sync is working
    
    return Promise.resolve();
  } catch (error) {
    console.error('Service Worker: Offline sync failed:', error);
    return Promise.reject(error);
  }
}

// Handle service worker updates
self.addEventListener('message', function(event) {
  console.log('Service Worker: Message received:', event.data);
  
  if (event.data && event.data.type) {
    switch (event.data.type) {
      case 'SKIP_WAITING':
        self.skipWaiting();
        break;
      case 'GET_VERSION':
        event.ports[0].postMessage({ version: CACHE_NAME });
        break;
    }
  }
});

console.log('Service Worker: Script loaded');