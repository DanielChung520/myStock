import { Typography, useTheme, Chip, Button } from '@mui/joy';
import '../component/shape.css';
import { useDynamicRoute } from './DynamicRoute';  // 引入 useDynamicRoute
import { useNavigate } from 'react-router-dom';  // 添加這行
import { useAuth } from '../../contexts/AuthContext';  // 添加這行

// 定義統一的 hover 顏色和效果
const commonHoverStyle = {
    backgroundColor: 'rgba(236, 137, 17, 0.8)',
    transform: 'scale(1.05)',  // 放大效果
    boxShadow: '0 4px 8px rgba(0, 0, 0, 0.3)',  // 陰影效果
    transition: 'all 0.3s ease',  // 平滑過渡效果
};

// 定義統一的陰影效果
const commonBoxShadow = '0 4px 12px rgba(0, 0, 0, 0.2)';

// 定義基礎 Chip 樣式
const baseChipStyle = {
    borderRadius: '20px',
    padding: '6px 12px',
    fontWeight: 500,
    fontSize: '0.75rem',
    backdropFilter: 'blur(4px)',
    transition: 'all 0.3s ease',
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
    '&:hover': {
        backgroundColor: 'rgba(236, 137, 17, 0.8)',
        transform: 'scale(1.05)',
        boxShadow: '0 6px 16px rgba(0, 0, 0, 0.3)',
    }
};

// 定義不同顏色的 Chip 樣式
const chipStyles = {
    yellow: {
        ...baseChipStyle,
        backgroundColor: 'rgba(98, 86, 7, 0.94)',
        '--Chip-background': 'rgba(98, 86, 7, 0.94)',
        '&:hover': {
            backgroundColor: 'rgba(236, 137, 17, 0.8)',
            transform: 'scale(1.05)',
            boxShadow: '0 6px 16px rgba(0, 0, 0, 0.3)',
        }
    },
    blue: {
        ...baseChipStyle,
        '&.MuiChip-root': {
            backgroundColor: 'rgba(15, 82, 117, 0.94)',
            '&:hover': {
                backgroundColor: 'rgba(236, 137, 17, 0.8)',
            }
        }
    },
    green: {
        ...baseChipStyle,
        '&.MuiChip-root': {
            backgroundColor: 'rgba(5, 92, 17, 0.9)',
            '&:hover': {
                backgroundColor: 'rgba(236, 137, 17, 0.8)',
            }
        }
    },
    red: {
        ...baseChipStyle,
        '&.MuiChip-root': {
            backgroundColor: 'rgba(144, 8, 8, 0.8)',
            '&:hover': {
                backgroundColor: 'rgba(236, 137, 17, 0.8)',
            }
        }
    },
    white: {
        ...baseChipStyle,
        '&.MuiChip-root': {
            backgroundColor: 'rgba(255, 255, 255, 0.15)',
            '&:hover': {
                backgroundColor: 'rgba(236, 137, 17, 0.8)',
            }
        }
    }
};

// 修改按鈕樣式定義
const buttonStyles = {
    base: {
        borderRadius: '20px',
        padding: '6px 12px',
        fontSize: '0.75rem',
        fontWeight: 500,
        color: 'white',
        minWidth: 'unset',
        transition: 'all 0.3s ease',
        boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
        '&:hover': {
            backgroundColor: 'rgba(236, 137, 17, 0.8)',
            transform: 'scale(1.05)',
            boxShadow: '0 6px 16px rgba(0, 0, 0, 0.3)',
        }
    },
    yellow: {
        backgroundColor: 'rgba(98, 86, 7, 0.94)',
    },
    blue: {
        backgroundColor: 'rgba(15, 82, 117, 0.94)',
    },
    darkBlue: {
        backgroundColor: 'rgba(9, 29, 106, 0.94)',
    },
    green: {
        backgroundColor: 'rgba(5, 92, 17, 0.9)',
    },
    red: {
        backgroundColor: 'rgba(144, 8, 8, 0.8)',
    },
    white: {
        backgroundColor: 'rgba(255, 255, 255, 0.15)',
    }
};

// 添加長方形按鈕樣式
const rectangleButtonStyles = {
    base: {
        borderRadius: '4px',  // 改為較小的圓角
        padding: '8px 16px',  // 調整內邊距使按鈕更長
        fontSize: '1rem',
        fontWeight: 500,
        color: 'white',
        minWidth: '100px',  // 設置最小寬度
        height: '80px',     // 固定高度
        transition: 'all 0.3s ease',
        boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
        '&:hover': {
            backgroundColor: 'rgba(236, 137, 17, 0.8)',
            transform: 'scale(1.05)',
            boxShadow: '0 6px 16px rgba(0, 0, 0, 0.3)',
        }
    },
    blue: {
        backgroundColor: 'rgba(15, 82, 117, 0.94)',
    }
};

// 新增連接線元件
const Connector = ({ direction = 'right', width = 40, color = 'rgba(255, 255, 255, 0.6)' }) => {
    const isLeft = direction === 'left';
    const isDown = direction === 'down';

    if (isDown) {
        return (
            <div style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                filter: 'drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2))',  // 為連接線添加陰影
            }}>
                <div className="connector" style={{
                    width: '2px',
                    height: `${width}px`,
                    backgroundColor: color,
                }} />
                <div style={{
                    width: '16px',
                    height: '8px',
                    backgroundColor: color,
                    clipPath: 'polygon(0% 0%, 100% 0%, 50% 100%)',
                    marginTop: '-1px',
                }} />
            </div>
        );
    }

    return (
        <div style={{
            display: 'flex',
            alignItems: 'center',
            filter: 'drop-shadow(0 2px 4px rgba(0, 0, 0, 0.2))',  // 為連接線添加陰影
        }}>
            {isLeft && (
                <div style={{
                    width: '8px',
                    height: '16px',
                    backgroundColor: color,
                    clipPath: 'polygon(100% 0%, 0% 50%, 100% 100%)',
                    marginRight: '-1px',
                }} />
            )}
            <div className="connector" style={{
                width: `${width}px`,
                height: '2px',
                backgroundColor: color,
            }} />
            {!isLeft && (
                <div style={{
                    width: '8px',
                    height: '16px',
                    backgroundColor: color,
                    clipPath: 'polygon(0% 0%, 100% 50%, 0% 100%)',
                    marginLeft: '-1px',
                }} />
            )}
        </div>
    );
};

function FlowChart() {
    const theme = useTheme();
    const isDark = theme.palette.mode === 'dark';
    const navigate = useNavigate();
    const { isAuthenticated } = useAuth();  // 添加這行

    // 定義功能編號映射
    const functionMapping = {
        'dashboard': 'A.1.4',
        'dataAnalysis': 'A.1.1',
        'trendPrediction': 'A.1.7',
        'marketInfo': 'A.2.1',
        'economy': 'A.2.2',
        'productVolume': 'A.2.3',
        'riverDynamics': 'A.2.4',
        'supplier': 'A.3.1',
        'devInfo': 'A.3.2',
        'edm': 'A.3.3',
        'customer': 'A.3.4',
        'salesOrder': 'A.2.3',
        'inventory': 'A.4.2',
        'purchase': 'A.4.3'
    };

    // 修改 handleNavigation 函數，添加功能檢查
    const handleNavigation = (key) => {
        // 首先檢查是否已登入
        if (!isAuthenticated) {
            navigate('/login');
            return;
        }

        const functionNo = functionMapping[key];
        
        // 如果功能編號不存在於映射中，直接返回
        if (!functionNo) {
            console.warn(`功能 ${key} 暫未開放`);
            navigate('/app/under-construction', { 
                state: { 
                    functionNo: key,
                    error: '功能暫未開放' 
                } 
            });
            return;
        }
        
        try {
            // 從 localStorage 獲取功能列表
            const functionList = JSON.parse(localStorage.getItem('functionList') || '[]');
            
            // 修改篩選邏輯，允許 A 和 X 開頭的功能
            const allowedFunctions = functionList.filter(item => 
                item.no.startsWith('A') || item.no.startsWith('X')
            );
            
            // 在過濾後的列表中查找對應的功能項
            const functionItem = allowedFunctions.find(item => item.no === functionNo);
            
            if (functionItem && functionItem.route) {
                const routePath = `/app/${functionItem.route}`;
                console.log('Navigating to:', routePath);
                navigate(routePath);
            } else {
                console.warn(`Route not found for function number: ${functionNo}`);
                navigate('/app/under-construction', { 
                    state: { 
                        functionNo,
                        error: '功能暫未開放' 
                    } 
                });
            }
        } catch (error) {
            console.error('Navigation error:', error);
            navigate('/app/under-construction', { 
                state: { 
                    functionNo,
                    error: error.message 
                } 
            });
        }
    };

    return (
        <div style={{
            width: '100%',
            height: '100%',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center'
        }}>
            <div className="flow-chart" style={{
                backgroundColor: isDark ? 'rgba(0, 0, 0, 0.4)' : 'rgba(255, 255, 255, 0.4)',
                borderRadius: '12px',
                padding: '0',
                boxShadow: '0 4px 20px rgba(0, 0, 0, 0.15)',
                width: '100vh',
                height: '60vh',
                position: 'relative',
            }}>
                {/* 標題區域 */}
                <div style={{
                    backgroundColor: 'rgba(30, 30, 30, 0.95)',
                    padding: '15px',
                    borderRadius: '12px 12px 0 0',
                    fontSize: '2.0rem',  // 增加基礎字體大小
                }}>
                    <Typography 
                        variant="h3" 
                        component="h2"
                        sx={{
                            textAlign: 'center',
                            color: 'white',
                            fontWeight: 600,
                            letterSpacing: '0.1em',
                            fontSize: '1.5rem',  // 明確設置字體大小
                            lineHeight: 1.2,  // 調整行高
                            textShadow: '0 2px 4px rgba(0, 0, 0, 0.3)',  // 添加文字陰影增加立體感
                        }}
                    >
                        企業商業智慧價值流程圖
                    </Typography>
                </div>

                {/* 內容區域容器 */}
                <div style={{
                    position: 'relative',
                    width: '100%',
                    height: 'calc(100% - 70px)',  // 扣除標題高度
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    padding: '20px 0',
                }}>
                    {/* 所有現有內容移到這裡 */}
                    <div style={{
                        position: 'relative',
                        width: '800px',
                        height: '600px',
                        top: '10px',
                    }}>
                        {/* 上方長方形區域 */}
                        <div style={{
                            position: 'absolute',
                            top: '80px',
                            left: '50%',
                            transform: 'translateX(-50%)',
                            width: '200px',  // 調整寬度以容納按鈕
                            height: '120px',
                            border: '2px dashed rgba(255, 255, 255, 0.6)',
                            borderRadius: '8px',
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            gap: '12px',
                            paddingTop: '8px',
                            boxShadow: commonBoxShadow,
                            backdropFilter: 'blur(10px)',
                            backgroundColor: 'rgba(233, 247, 36, 0.15)',
                            zIndex: 1,
                        }}>
                            <Typography
                                component="div"
                                sx={{
                                    color: 'white',
                                    fontSize: '0.8rem',
                                    fontWeight: 'bold',
                                    textAlign: 'center',
                                    letterSpacing: '0.1em',
                                }}
                            >
                                情報收集/觀測
                            </Typography>
                            
                            {/* 2x2 按鈕網格 */}
                            <div style={{
                                display: 'grid',
                                gridTemplateColumns: 'repeat(2, 1fr)',
                                gap: '8px',
                                padding: '0 12px',
                            }}>
                                <Button
                                    size="sm"
                                    sx={{ ...buttonStyles.base, ...buttonStyles.yellow }}
                                    onClick={() => handleNavigation('marketInfo')}
                                >
                                    商城情報
                                </Button>
                                <Button
                                    size="sm"
                                    sx={{ ...buttonStyles.base, ...buttonStyles.blue }}
                                    onClick={() => handleNavigation('economy')}
                                >
                                    總體經濟
                                </Button>
                                <Button
                                    size="sm"
                                    sx={{ ...buttonStyles.base, ...buttonStyles.green }}
                                    onClick={() => handleNavigation('productVolume')}
                                >
                                    產品聲量
                                </Button>
                                <Button
                                    size="sm"
                                    sx={{ ...buttonStyles.base, ...buttonStyles.red }}
                                    onClick={() => handleNavigation('riverDynamics')}
                                >
                                    產業動態
                                </Button>
                            </div>
                        </div>
                        <svg
                            width="280px"
                            height="100%"
                            viewBox="0 0 280 160"
                            style={{
                                filter: 'drop-shadow(0 4px 12px rgba(0, 0, 0, 0.2))',
                                position: 'absolute',
                                top: 0,
                                left: '50%',
                                transform: 'translateX(-50%)',
                            }}
                        >
                            <defs>
                                <filter id="hexagonShadow" x="-20%" y="-20%" width="140%" height="140%">
                                    <feDropShadow 
                                        dx="4" 
                                        dy="8" 
                                        stdDeviation="12"
                                        floodColor="rgba(0, 0, 0, 0.6)"
                                    />
                                </filter>
                            </defs>
                            <path
                                d="M20,80 L40,20 H240 L260,80 L240,140 H40 L20,80"
                                fill="rgba(0, 123, 255, 0.18)"
                                stroke="rgba(255, 255, 255, 0.3)"
                                strokeWidth="2"
                                filter="url(#hexagonShadow)"
                            />
                        </svg>

                        <div style={{
                            position: 'absolute',
                            top: '50%',
                            left: '50%',
                            transform: 'translate(-50%, -50%)',
                            zIndex: 1,
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            gap: '4px',
                            width: '200px'
                        }}>
                            <Typography
                                component="div"
                                sx={{
                                    color: 'white',
                                    fontSize: '0.8rem',
                                    fontWeight: 'bold',
                                    lineHeight: 1.2
                                }}
                            >
                                泛台
                            </Typography>
                            <Typography
                                component="div"
                                sx={{
                                    color: 'white',
                                    fontSize: '0.6rem',
                                    lineHeight: 1.2,
                                    textAlign: 'center'
                                }}
                            >
                                整合服務平台
                            </Typography>
                            <Button
                                size="sm"
                                sx={{ ...buttonStyles.base, ...buttonStyles.darkBlue }}
                                onClick={() => handleNavigation('dashboard')}
                            >
                                Dashboard
                            </Button>
                            <div style={{
                                display: 'flex',
                                gap: '6px',
                                marginTop: '2px',
                                flexWrap: 'wrap',
                                justifyContent: 'center'
                            }}>
                                <Button
                                    size="sm"
                                    sx={{ ...buttonStyles.base, ...buttonStyles.green }}
                                    onClick={() => handleNavigation('dataAnalysis')}
                                >
                                    數據分析
                                </Button>
                                <Button
                                    size="sm"
                                    sx={{ ...buttonStyles.base, ...buttonStyles.red }}
                                    onClick={() => handleNavigation('trendPrediction')}
                                >
                                    趨勢預測
                                </Button>
                            </div>
                        </div>
                        <div style={{
                            position: 'absolute',
                            top: '50%',
                            left: '10px',
                            transform: 'translateY(-50%)',
                            zIndex: 1,
                            display: 'flex',
                            gap: '0px',
                            alignItems: 'center'
                        }}>
                            <Button
                                size="sm"
                                sx={{ ...rectangleButtonStyles.base, ...rectangleButtonStyles.blue }}
                                onClick={() => handleNavigation('supplier')}
                            >
                                供應夥伴
                            </Button>
                            <Connector direction="left" />
                            <Button
                                size="sm"
                                sx={{ ...buttonStyles.base, ...buttonStyles.yellow }}
                                onClick={() => handleNavigation('devInfo')}
                            >
                                開發情報
                            </Button>
                            <Connector direction="left" />
                        </div>
                        <div style={{
                            position: 'absolute',
                            top: '50%',
                            left: '520px',
                            transform: 'translateY(-50%)',
                            zIndex: 2,
                        }}>
                            <Connector direction="right" />
                        </div>
                        <div style={{
                            position: 'absolute',
                            top: '50%',
                            left: '570px',
                            transform: 'translateY(-50%)',
                            zIndex: 1,
                            display: 'flex',
                            gap: '0px',
                            alignItems: 'center'
                        }}>
                            <Button
                                size="sm"
                                sx={{ ...buttonStyles.base, ...buttonStyles.yellow }}
                                onClick={() => handleNavigation('edm')}
                            >
                                e-DM
                            </Button>
                            <Connector direction="right" />
                            <Button
                                size="sm"
                                sx={{ ...rectangleButtonStyles.base, ...rectangleButtonStyles.blue }}
                                onClick={() => handleNavigation('customer')}
                            >
                                客戶買主
                            </Button>
                        </div>
                        {/* 添加垂直連接線 六邊形上方 */}
                        <div style={{
                            position: 'absolute',
                            top: '200px',  // 調整位置使其連接虛線框和六邊形
                            left: '50%',
                            transform: 'translateX(-50%)',
                            zIndex: 1,
                        }}>
                            <Connector direction="down" width={30} />
                        </div>
                    </div>

                    {/* 下方長方形區域 - 改用相對位置 */}
                    <div style={{
                        position: 'absolute',
                        top: 'calc(50% + 105px)',  // 相對於中心點向下偏移
                        left: '50%',
                        transform: 'translateX(-50%)',
                        width: '200px',
                        height: '120px',
                        border: '2px dashed rgba(255, 255, 255, 0.6)',
                        borderRadius: '8px',
                        display: 'flex',
                        flexDirection: 'column',
                        alignItems: 'center',
                        gap: '8px',
                        paddingTop: '12px',
                        paddingBottom: '8px',
                        boxShadow: commonBoxShadow,
                        backdropFilter: 'blur(10px)',
                        backgroundColor: 'rgba(248, 193, 193, 0.35)',
                        zIndex: 1,
                    }}>
                        {/* 第一行按鈕 */}
                        <Button
                            size="sm"
                            sx={{ ...buttonStyles.base, ...buttonStyles.yellow }}
                            onClick={() => handleNavigation('salesOrder')}
                        >
                            銷售訂單
                        </Button>

                        {/* 第二行按鈕容器 */}
                        <div style={{
                            display: 'flex',
                            gap: '8px',
                        }}>
                            <Button
                                size="sm"
                                sx={{ ...buttonStyles.base, ...buttonStyles.green }}
                                onClick={() => handleNavigation('inventory')}
                            >
                                庫存信息
                            </Button>
                            <Button
                                size="sm"
                                sx={{ ...buttonStyles.base, ...buttonStyles.red }}
                                onClick={() => handleNavigation('purchase')}
                            >
                                採購信息
                            </Button>
                        </div>

                        {/* 原有的標題文字 */}
                        <Typography
                            component="div"
                            sx={{
                                color: 'white',
                                fontSize: '0.8rem',
                                fontWeight: 'bold',
                                textAlign: 'center',
                                letterSpacing: '0.1em',
                                marginTop: 'auto',  // 將文字推到底部
                            }}
                        >
                            導入ERP
                        </Typography>
                    </div>

                    {/* 添加垂直連接線 六邊形下方 向上 - 改用相對位置 */}
                    <div style={{
                        position: 'absolute',
                        top: 'calc(50% + 70px)',  // 相對於中心點向下偏移
                        left: '50%',
                        transform: 'translateX(-50%) rotate(180deg)',
                        zIndex: 1,
                    }}>
                        <Connector direction="down" width={30} />
                    </div>
                </div>
            </div>
        </div>
    );
}

export default FlowChart; 