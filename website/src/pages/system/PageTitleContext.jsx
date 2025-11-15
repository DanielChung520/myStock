import React, { createContext, useContext, useState } from 'react';

const PageTitleContext = createContext({
  pageTitle: '',
  setPageTitle: () => {},
});

export function PageTitleProvider({ children }) {
  const [pageTitle, setPageTitle] = useState('');

  const contextValue = {
    pageTitle,
    setPageTitle,
    styles: {
      header: {
        backdropFilter: 'blur(20px)',
        position: 'sticky',
        top: 0,
        zIndex: 1100
      },
      title: {}
    }
  };

  return (
    <PageTitleContext.Provider value={contextValue}>
      {children}
    </PageTitleContext.Provider>
  );
}

export function usePageTitle() {
  const context = useContext(PageTitleContext);
  if (!context) {
    throw new Error('usePageTitle must be used within a PageTitleProvider');
  }
  return context;
} 