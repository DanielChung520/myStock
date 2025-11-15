import {
  Table,
  Sheet
} from '@mui/joy';

// 表格容器
<Sheet
  variant="outlined"
  sx={{
    borderRadius: 'sm',
    boxShadow: 'sm',
    '--Table-headerUnderlineThickness': '1px',
    '--TableCell-height': '48px'
  }}
>
  <Table
    hoverRow
    sx={{
      '--TableCell-paddingX': '1rem',
      '--TableCell-paddingY': '0.75rem',
      '& tr > *:not(:first-of-type)': { textAlign: 'right' },
    }}
  >
    {/* 表头 */}
    <thead>
      <tr>
        <th>Invoice</th>
        <th>Date</th>
        <th>Status</th>
        <th>Customer</th>
        <th></th>
      </tr>
    </thead>
    
    {/* 表格内容 */}
    <tbody>
      {data.map((row) => (
        <tr key={row.id}>
          <td>{row.invoice}</td>
          <td>{row.date}</td>
          <td>
            <Chip 
              size="sm" 
              variant="soft"
              color={
                row.status === 'Paid' ? 'success' :
                row.status === 'Refunded' ? 'neutral' : 'danger'
              }
            >
              {row.status}
            </Chip>
          </td>
          <td>{row.customer}</td>
          <td>
            <IconButton size="sm" variant="plain">
              <DownloadRoundedIcon />
            </IconButton>
          </td>
        </tr>
      ))}
    </tbody>
  </Table>
</Sheet> 