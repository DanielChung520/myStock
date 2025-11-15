import React, { useState, useEffect } from "react";
import '../styles/compass.css';

const Compass = ({ direction = 0 }) => {
  const [currentDirection, setCurrentDirection] = useState(direction);
  const [arrowStyle, setArrowStyle] = useState({
    transform: 'rotate(0deg)'
  });

  // 生成隨機風向角度 (0-360)
  const getRandomDirection = () => {
    return Math.floor(Math.random() * 360);
  };

  // 更新指標方向
  const updateArrow = (newDirection) => {
    setCurrentDirection(newDirection);
    setArrowStyle({
      transform: `rotate(${newDirection}deg)`
    });
  };

  useEffect(() => {
    // 初始化方向
    updateArrow(direction);

    // 每10秒更新一次方向
    const interval = setInterval(() => {
      const newDirection = getRandomDirection();
      updateArrow(newDirection);
    }, 10000);

    // 清理定時器
    return () => clearInterval(interval);
  }, [direction]);

  return (
    <div className="compass">
      <div className="arrow" style={arrowStyle} />
      <div className="compass-circle" />
    </div>
  );
};

export default Compass;
