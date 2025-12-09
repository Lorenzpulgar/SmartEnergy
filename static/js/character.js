// Three.js 3D Character Animation
// Since we don't have external assets, we will create a procedural "Robot/Spirit" character using primitives.

const container = document.getElementById('canvas-container');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, 1, 0.1, 1000); // Square aspect ratio for the small box

const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
renderer.setSize(200, 200);
container.appendChild(renderer.domElement);

// Lighting
const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
scene.add(ambientLight);

const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
dirLight.position.set(5, 5, 5);
scene.add(dirLight);

// Character Group
const character = new THREE.Group();
scene.add(character);

// Head
const headGeometry = new THREE.SphereGeometry(0.8, 32, 32);
const headMaterial = new THREE.MeshPhongMaterial({ color: 0x8bc34a, shininess: 100 });
const head = new THREE.Mesh(headGeometry, headMaterial);
head.position.y = 1;
character.add(head);

// Eyes (Glowing)
const eyeGeometry = new THREE.SphereGeometry(0.15, 16, 16);
const eyeMaterial = new THREE.MeshBasicMaterial({ color: 0x00ff00 }); // Glowing green

const leftEye = new THREE.Mesh(eyeGeometry, eyeMaterial);
leftEye.position.set(-0.3, 1.1, 0.6);
character.add(leftEye);

const rightEye = new THREE.Mesh(eyeGeometry, eyeMaterial);
rightEye.position.set(0.3, 1.1, 0.6);
character.add(rightEye);

// Body (Floating particles/torso)
const bodyGeometry = new THREE.ConeGeometry(0.6, 1.5, 32);
const bodyMaterial = new THREE.MeshPhongMaterial({ color: 0x4caf50, transparent: true, opacity: 0.8 });
const bodyMesh = new THREE.Mesh(bodyGeometry, bodyMaterial);
bodyMesh.position.y = -0.2;
bodyMesh.rotation.x = Math.PI; // Upside down cone
character.add(bodyMesh);

// Rings (Orbiting)
const ringGeometry = new THREE.TorusGeometry(1.2, 0.05, 16, 100);
const ringMaterial = new THREE.MeshBasicMaterial({ color: 0xffeb3b });
const ring = new THREE.Mesh(ringGeometry, ringMaterial);
character.add(ring);

const ring2 = new THREE.Mesh(ringGeometry, ringMaterial);
ring2.rotation.x = Math.PI / 2;
character.add(ring2);

camera.position.z = 3.5;
camera.position.y = 0.5;

// Animation Loop
let time = 0;

function animate() {
    requestAnimationFrame(animate);
    time += 0.02;

    // Bobbing motion
    character.position.y = Math.sin(time) * 0.1;

    // Rotation
    character.rotation.y += 0.01;

    // Rings rotation
    ring.rotation.x += 0.02;
    ring.rotation.y += 0.02;
    ring2.rotation.x -= 0.02;
    ring2.rotation.z += 0.02;

    // Eye blinking logic could go here

    // Interact with mouse (simple look at)
    // Not implemented fully for simplicity, but the character spins.

    renderer.render(scene, camera);
}

animate();

// Handle Window Resize (though container is fixed size, good practice)
window.addEventListener('resize', () => {
    // For this specific small container, we might not need to resize often
    // but if we did:
    // camera.aspect = container.clientWidth / container.clientHeight;
    // camera.updateProjectionMatrix();
    // renderer.setSize(container.clientWidth, container.clientHeight);
});
