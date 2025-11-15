import React, { useState } from 'react';
import { 
  Box, 
  TextField, 
  Button, 
  Grid, 
  Paper,
  Typography,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Slider,
  FormGroup,
  FormControlLabel,
  Checkbox
} from '@mui/material';

function ModelTrainingTab() {
  const [ticker, setTicker] = useState('');
  const [modelType, setModelType] = useState('xgboost');
  const [trainSize, setTrainSize] = useState(70);
  const [features, setFeatures] = useState({
    ma: true,
    rsi: true,
    macd: true,
    volume: true,
    vp_pattern: true
  });
  const [loading, setLoading] = useState(false);
  const [trainingResult, setTrainingResult] = useState(null);

  const handleFeatureChange = (event) => {
    setFeatures({
      ...features,
      [event.target.name]: event.target.checked,
    });
  };

  const handleTrain = async () => {
    if (!ticker) {
      alert('請輸入股票代碼');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('/api/train/model', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ticker,
          model_type: modelType,
          train_size: trainSize,
          features: Object.keys(features).filter(key => features[key])
        }),
      });

      const data = await response.json();
      if (data.status === 'success') {
        setTrainingResult(data.data);
      } else {
        alert(data.message);
      }
    } catch (error) {
      console.error('訓練錯誤:', error);
      alert('模型訓練過程中發生錯誤');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={3}>
          <Grid item xs={12} sm={6}>
            <TextField
              fullWidth
              label="股票代碼"
              value={ticker}
              onChange={(e) => setTicker(e.target.value)}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <FormControl fullWidth>
              <InputLabel>模型類型</InputLabel>
              <Select
                value={modelType}
                label="模型類型"
                onChange={(e) => setModelType(e.target.value)}
              >
                <MenuItem value="xgboost">XGBoost</MenuItem>
                <MenuItem value="random_forest">隨機森林</MenuItem>
                <MenuItem value="svm">SVM</MenuItem>
                <MenuItem value="lstm">LSTM</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          <Grid item xs={12}>
            <Typography gutterBottom>訓練集比例</Typography>
            <Slider
              value={trainSize}
              onChange={(e, newValue) => setTrainSize(newValue)}
              valueLabelDisplay="auto"
              min={50}
              max={90}
            />
          </Grid>
          
          <Grid item xs={12}>
            <Typography gutterBottom>選擇特征</Typography>
            <FormGroup row>
              <FormControlLabel
                control={
                  <Checkbox
                    checked={features.ma}
                    onChange={handleFeatureChange}
                    name="ma"
                  />
                }
                label="移動平均"
              />
              <FormControlLabel
                control={
                  <Checkbox
                    checked={features.rsi}
                    onChange={handleFeatureChange}
                    name="rsi"
                  />
                }
                label="RSI"
              />
              <FormControlLabel
                control={
                  <Checkbox
                    checked={features.macd}
                    onChange={handleFeatureChange}
                    name="macd"
                  />
                }
                label="MACD"
              />
              <FormControlLabel
                control={
                  <Checkbox
                    checked={features.volume}
                    onChange={handleFeatureChange}
                    name="volume"
                  />
                }
                label="成交量"
              />
              <FormControlLabel
                control={
                  <Checkbox
                    checked={features.vp_pattern}
                    onChange={handleFeatureChange}
                    name="vp_pattern"
                  />
                }
                label="量價模式"
              />
            </FormGroup>
          </Grid>
          
          <Grid item xs={12}>
            <Button
              fullWidth
              variant="contained"
              onClick={handleTrain}
              disabled={loading}
            >
              {loading ? <CircularProgress size={24} /> : '開始訓練'}
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {trainingResult && (
        <Paper sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom>
            訓練結果
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6}>
              <Typography>模型類型: {trainingResult.model_type}</Typography>
              <Typography>準確率: {trainingResult.accuracy}%</Typography>
              <Typography>精確率: {trainingResult.precision}%</Typography>
              <Typography>召回率: {trainingResult.recall}%</Typography>
            </Grid>
            <Grid item xs={12} sm={6}>
              <Typography>F1分數: {trainingResult.f1_score}</Typography>
              <Typography>訓練時間: {trainingResult.training_time}s</Typography>
              <Typography>特徵數量: {trainingResult.feature_count}</Typography>
              <Typography>模型大小: {trainingResult.model_size}MB</Typography>
            </Grid>
          </Grid>
        </Paper>
      )}
    </Box>
  );
}

export default ModelTrainingTab; 