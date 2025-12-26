/* Simple Three.js particle field with colorful motion and parallax. */
(function () {
  const container = document.getElementById('bg');
  if (!container) return;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 1, 2000);
  camera.position.z = 400;

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(window.devicePixelRatio || 1);
  renderer.setSize(window.innerWidth, window.innerHeight);
  container.appendChild(renderer.domElement);

  // Particles with varied colors
  const particleCount = 1200;
  const geometry = new THREE.BufferGeometry();
  const positions = new Float32Array(particleCount * 3);
  const colors = new Float32Array(particleCount * 3);

  for (let i = 0; i < particleCount; i++) {
    const r = 200 + Math.random() * 800;
    const theta = Math.random() * Math.PI * 2;
    const phi = (Math.random() - 0.5) * Math.PI;
    positions[i * 3] = r * Math.cos(theta) * Math.cos(phi);
    positions[i * 3 + 1] = r * Math.sin(phi) * 0.6;
    positions[i * 3 + 2] = r * Math.sin(theta) * Math.cos(phi);

    // Colorful particles - blues, purples, and cyans
    const rand = Math.random();
    if (rand < 0.33) {
      colors[i * 3] = 0.4 + Math.random() * 0.6;     // Red
      colors[i * 3 + 1] = 0.7 + Math.random() * 0.3; // Green (cyan)
      colors[i * 3 + 2] = 1.0;                        // Blue
    } else if (rand < 0.66) {
      colors[i * 3] = 0.7 + Math.random() * 0.3;     // Red (magenta)
      colors[i * 3 + 1] = 0.3 + Math.random() * 0.4; // Green
      colors[i * 3 + 2] = 0.9 + Math.random() * 0.1; // Blue
    } else {
      colors[i * 3] = 0.3 + Math.random() * 0.4;     // Red (blue)
      colors[i * 3 + 1] = 0.5 + Math.random() * 0.3; // Green
      colors[i * 3 + 2] = 1.0;                        // Blue
    }
  }

  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

  const material = new THREE.PointsMaterial({
    size: 1.5,
    transparent: true,
    opacity: 0.85,
    vertexColors: true,
    sizeAttenuation: true
  });
  const points = new THREE.Points(geometry, material);
  scene.add(points);

  // Multi-colored lights
  const light1 = new THREE.PointLight(0x0088ff, 0.8, 1500);
  light1.position.set(300, 200, 200);
  scene.add(light1);

  const light2 = new THREE.PointLight(0xff00ff, 0.8, 1500);
  light2.position.set(-300, -200, 200);
  scene.add(light2);

  const light3 = new THREE.PointLight(0x00ffff, 0.6, 1500);
  light3.position.set(0, 300, -200);
  scene.add(light3);

  const ambient = new THREE.AmbientLight(0xffffff, 0.2);
  scene.add(ambient);

  let mouseX = 0, mouseY = 0;
  document.addEventListener('mousemove', (e) => {
    mouseX = (e.clientX - window.innerWidth / 2) / window.innerWidth;
    mouseY = (e.clientY - window.innerHeight / 2) / window.innerHeight;
  });

  function onResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  }
  window.addEventListener('resize', onResize, false);

  function animate() {
    requestAnimationFrame(animate);
    points.rotation.y += 0.0008;
    points.rotation.x += 0.0004;
    camera.position.x += (mouseX * 120 - camera.position.x) * 0.03;
    camera.position.y += (-mouseY * 80 - camera.position.y) * 0.03;
    
    // Animate lights
    light1.position.x = 300 * Math.cos(Date.now() * 0.0002);
    light1.position.z = 200 * Math.sin(Date.now() * 0.0003);
    light2.position.y = -200 + 100 * Math.sin(Date.now() * 0.0002);
    
    renderer.render(scene, camera);
  }

  // create burst particles at a world position
  function createBurst(worldPos) {
    const burstCount = 120;
    const bGeom = new THREE.BufferGeometry();
    const bPos = new Float32Array(burstCount * 3);
    const bCol = new Float32Array(burstCount * 3);

    for (let i = 0; i < burstCount; i++) {
      const spread = 40 + Math.random() * 120;
      const theta = Math.random() * Math.PI * 2;
      const phi = (Math.random() - 0.5) * Math.PI;
      bPos[i * 3] = worldPos.x + spread * Math.cos(theta) * Math.cos(phi);
      bPos[i * 3 + 1] = worldPos.y + spread * Math.sin(phi);
      bPos[i * 3 + 2] = worldPos.z + spread * Math.sin(theta) * Math.cos(phi);

      const t = Math.random();
      bCol[i * 3] = 0.6 + 0.4 * t;
      bCol[i * 3 + 1] = 0.7 * (1 - t) + 0.3 * t;
      bCol[i * 3 + 2] = 1.0;
    }

    bGeom.setAttribute('position', new THREE.BufferAttribute(bPos, 3));
    bGeom.setAttribute('color', new THREE.BufferAttribute(bCol, 3));
    const bMat = new THREE.PointsMaterial({ size: 6, transparent: true, opacity: 0.95, vertexColors: true });
    const burst = new THREE.Points(bGeom, bMat);
    scene.add(burst);

    // animate burst fade and remove
    const start = Date.now();
    const duration = 900 + Math.random() * 600;
    (function fade() {
      const elapsed = Date.now() - start;
      const t = elapsed / duration;
      if (t >= 1) {
        scene.remove(burst);
        bGeom.dispose();
        bMat.dispose();
        return;
      }
      bMat.opacity = 1 - t;
      // expand burst
      burst.scale.x = burst.scale.y = burst.scale.z = 1 + t * 0.8;
      requestAnimationFrame(fade);
    })();
  }

  // convert client coords to world position roughly in front of camera
  function clientToWorld(clientX, clientY) {
    const mouse = new THREE.Vector2();
    mouse.x = (clientX / window.innerWidth) * 2 - 1;
    mouse.y = -(clientY / window.innerHeight) * 2 + 1;
    const vector = new THREE.Vector3(mouse.x, mouse.y, 0.5);
    vector.unproject(camera);
    const dir = vector.sub(camera.position).normalize();
    const distance = 300;
    return camera.position.clone().add(dir.multiplyScalar(distance));
  }

  // click / touch interactions
  document.addEventListener('click', (e) => {
    const pos = clientToWorld(e.clientX, e.clientY);
    createBurst(pos);
  });
  document.addEventListener('touchstart', (e) => {
    const t = e.touches[0];
    const pos = clientToWorld(t.clientX, t.clientY);
    createBurst(pos);
  }, { passive: true });

  animate();

})();
