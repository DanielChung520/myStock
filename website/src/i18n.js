import i18n from 'i18next';
import { initReactI18next } from '../node_modules/react-i18next';
import zhTW from '@locales/zh-TW.js';
import enUS from '@locales/en-US.js';

i18n
  .use(initReactI18next)
  .init({
    resources: {
      'zh-TW': {
        translation: zhTW
      },
      'en-US': {
        translation: enUS
      }
    },
    lng: 'zh-TW',
    fallbackLng: 'zh-TW',
    interpolation: {
      escapeValue: false
    }
  });

export default i18n; 