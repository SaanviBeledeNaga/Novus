import React, { useEffect, useRef } from 'react';

const GlowBackground = () => {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    let animationFrameId;

    const mouse = { x: 0, y: 0, active: false, moving: false };
    let mouseTimeout;

    const handleMouseMove = (e) => {
      mouse.x = e.clientX;
      mouse.y = e.clientY;
      mouse.active = true;
      mouse.moving = true;
      clearTimeout(mouseTimeout);
      mouseTimeout = setTimeout(() => { mouse.moving = false; }, 2000);
    };

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    window.addEventListener('mousemove', handleMouseMove);
    window.addEventListener('mouseleave', () => { mouse.active = false; });
    window.addEventListener('resize', resize);
    resize();

    const colors = ['#4338ca', '#7e22ce', '#0e7490']; // Indigo, Violet, Teal
    const particleCount = 25; 
    const particles = [];
    
    class Particle {
      constructor() {
        this.reset();
      }

      reset() {
        this.x = Math.random() * canvas.width;
        this.y = Math.random() * canvas.height;
        this.size = Math.random() * 200 + 150; // Huge blobs
        this.baseSpeedX = (Math.random() - 0.5) * 0.2;
        this.baseSpeedY = (Math.random() - 0.5) * 0.2;
        this.speedX = this.baseSpeedX;
        this.speedY = this.baseSpeedY;
        this.color = colors[Math.floor(Math.random() * colors.length)];
        this.opacity = Math.random() * 0.15 + 0.05; // Very subtle
      }

      update() {
        if (mouse.active) {
          const dx = mouse.x - this.x;
          const dy = mouse.y - this.y;
          const distance = Math.sqrt(dx * dx + dy * dy);
          const maxDistance = 350;
          const minDistance = 100; // Personal space bubble

          if (distance < maxDistance) {
            const force = (maxDistance - distance) / maxDistance;
            
            if (distance > minDistance) {
              // Gentle attraction
              this.speedX += (dx / distance) * force * 0.04;
              this.speedY += (dy / distance) * force * 0.04;
            } else {
              // Gentle repulsion to prevent bunching
              const repulsionForce = (minDistance - distance) / minDistance;
              this.speedX -= (dx / distance) * repulsionForce * 0.15;
              this.speedY -= (dy / distance) * repulsionForce * 0.15;
            }
            
            // Friction/Damping to keep it smooth
            this.speedX *= 0.98;
            this.speedY *= 0.98;
          } else {
            this.speedX += (this.baseSpeedX - this.speedX) * 0.02;
            this.speedY += (this.baseSpeedY - this.speedY) * 0.02;
          }
        } else {
          this.speedX += (this.baseSpeedX - this.speedX) * 0.03;
          this.speedY += (this.baseSpeedY - this.speedY) * 0.03;
        }

        this.x += this.speedX;
        this.y += this.speedY;

        if (this.x < 0 || this.x > canvas.width) this.speedX *= -1;
        if (this.y < 0 || this.y > canvas.height) this.speedY *= -1;
      }

      draw() {
        const gradient = ctx.createRadialGradient(this.x, this.y, 0, this.x, this.y, this.size);
        gradient.addColorStop(0, this.color);
        gradient.addColorStop(1, 'transparent');
        
        ctx.save();
        ctx.globalAlpha = this.opacity;
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }

    const init = () => {
      particles.length = 0;
      for (let i = 0; i < particleCount; i++) {
        particles.push(new Particle());
      }
    }; 
    
    init();

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      particles.forEach(p => {
        p.update();
        p.draw();
      });
      animationFrameId = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      window.removeEventListener('resize', resize);
      window.removeEventListener('mousemove', handleMouseMove);
      window.removeEventListener('mouseleave', () => { mouse.active = false; });
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 0,
        pointerEvents: 'none'
      }}
    />
  );
};

export default GlowBackground;
