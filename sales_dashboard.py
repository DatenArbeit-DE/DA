import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from mysql_connection import MysqlConnection
from datetime import datetime
import json

# 数据库连接函数
def get_data_from_db():
    try:
        db = MysqlConnection()
        connection, cursor = db.connect_to_mysql()
        if connection:
            # 读取销售数据
            query = "SELECT * FROM sales_data"
            df = pd.read_sql(query, connection)
            db.close_connection(connection, cursor)
            
            # 确保数据类型正确
            df['year'] = pd.to_numeric(df['year'])
            df['revenue'] = pd.to_numeric(df['revenue'])
            
            # 打印数据框信息
            print("\n数据框信息:")
            print(df.info())
            print("\n数据框前几行:")
            print(df.head())
            
            return df
        return pd.DataFrame()
    except Exception as e:
        print(f"数据库连接错误: {e}")
        return pd.DataFrame()

# 初始化Dash应用
app = dash.Dash(__name__)

# 获取数据
df = get_data_from_db()

# 检查数据是否为空
if df.empty:
    print("警告：没有获取到数据，将使用示例数据进行演示")
    # 创建示例数据
    df = pd.DataFrame({
        'year': [2021, 2021, 2021, 2022, 2022],
        'sales_region': ['北京', '上海', '广州', '北京', '上海'],
        'department': ['销售二部', '销售二部', '销售二部', '销售二部', '销售二部'],
        'revenue': [1000000, 2000000, 1500000, 2500000, 3000000]
    })

# 定义布局
app.layout = html.Div([
    html.H1("销售数据可视化仪表板", style={'textAlign': 'center'}),
    
    # 年份选择器
    dcc.Slider(
        id='year-slider',
        min=df['year'].min(),
        max=df['year'].max(),
        value=df['year'].min(),
        marks={str(year): str(year) for year in df['year'].unique()},
        step=None
    ),
    
    # 左侧图表
    html.Div([
        # 饼图
        dcc.Graph(id='sales-pie-chart'),
        # 部门销售金额
        dcc.Graph(id='department-sales'),
        # 地区销售金额
        dcc.Graph(id='region-sales')
    ], style={'width': '30%', 'display': 'inline-block', 'vertical-align': 'top'}),
    
    # 中间地图
    html.Div([
        dcc.Graph(id='china-map'),
        dcc.Graph(id='top-provinces')
    ], style={'width': '40%', 'display': 'inline-block'}),
    
    # 右侧图表
    html.Div([
        dcc.Graph(id='department-yearly-sales')
    ], style={'width': '30%', 'display': 'inline-block', 'vertical-align': 'top'})
])

# 回调函数 - 饼图
@app.callback(
    Output('sales-pie-chart', 'figure'),
    Input('year-slider', 'value')
)
def update_pie_chart(selected_year):
    try:
        filtered_df = df[df['year'] == selected_year]
        if filtered_df.empty:
            return go.Figure().add_annotation(text="没有数据", showarrow=False)
        
        fig = px.pie(filtered_df, values='revenue', names='sales_region',
                     title=f'{selected_year}年各地区销售总额')
        return fig
    except Exception as e:
        print(f"饼图更新错误: {e}")
        return go.Figure().add_annotation(text="图表生成错误", showarrow=False)

# 回调函数 - 部门销售金额
@app.callback(
    Output('department-sales', 'figure'),
    Input('year-slider', 'value')
)
def update_department_sales(selected_year):
    try:
        filtered_df = df[df['year'] == selected_year]
        if filtered_df.empty:
            return go.Figure().add_annotation(text="没有数据", showarrow=False)
            
        dept_sales = filtered_df.groupby('department')['revenue'].sum().sort_values(ascending=False)
        
        fig = go.Figure(data=[
            go.Bar(x=dept_sales.index, y=dept_sales.values)
        ])
        fig.update_layout(title=f'{selected_year}年各部门销售金额',
                         xaxis_title='部门',
                         yaxis_title='销售金额')
        return fig
    except Exception as e:
        print(f"部门销售图更新错误: {e}")
        return go.Figure().add_annotation(text="图表生成错误", showarrow=False)

# 回调函数 - 地区销售金额
@app.callback(
    Output('region-sales', 'figure'),
    Input('year-slider', 'value')
)
def update_region_sales(selected_year):
    try:
        filtered_df = df[df['year'] == selected_year]
        if filtered_df.empty:
            return go.Figure().add_annotation(text="没有数据", showarrow=False)
            
        region_sales = filtered_df.groupby('sales_region')['revenue'].sum().sort_values(ascending=False)
        
        fig = go.Figure(data=[
            go.Bar(x=region_sales.index, y=region_sales.values)
        ])
        fig.update_layout(title=f'{selected_year}年各地区销售金额',
                         xaxis_title='地区',
                         yaxis_title='销售金额')
        return fig
    except Exception as e:
        print(f"地区销售图更新错误: {e}")
        return go.Figure().add_annotation(text="图表生成错误", showarrow=False)

# 回调函数 - 中国地图
@app.callback(
    Output('china-map', 'figure'),
    Input('year-slider', 'value')
)
def update_china_map(selected_year):
    try:
        filtered_df = df[df['year'] == selected_year]
        if filtered_df.empty:
            return go.Figure().add_annotation(text="没有数据", showarrow=False)
            
        # 使用简单的散点图代替复杂的地图
        fig = go.Figure(data=[
            go.Scatter(x=filtered_df['sales_region'], y=filtered_df['revenue'],
                      mode='markers', text=filtered_df['sales_region'])
        ])
        fig.update_layout(title=f'{selected_year}年各省份销售数据',
                         xaxis_title='地区',
                         yaxis_title='销售金额')
        return fig
    except Exception as e:
        print(f"地图更新错误: {e}")
        return go.Figure().add_annotation(text="图表生成错误", showarrow=False)

# 回调函数 - 销售额排名前8的省份
@app.callback(
    Output('top-provinces', 'figure'),
    Input('year-slider', 'value')
)
def update_top_provinces(selected_year):
    try:
        filtered_df = df[df['year'] == selected_year]
        if filtered_df.empty:
            return go.Figure().add_annotation(text="没有数据", showarrow=False)
            
        top_provinces = filtered_df.groupby('sales_region')['revenue'].sum().nlargest(8)
        
        fig = go.Figure(data=[
            go.Bar(x=top_provinces.index, y=top_provinces.values)
        ])
        fig.update_layout(title=f'{selected_year}年销售额前8省份',
                         xaxis_title='省份',
                         yaxis_title='销售金额')
        return fig
    except Exception as e:
        print(f"省份排名图更新错误: {e}")
        return go.Figure().add_annotation(text="图表生成错误", showarrow=False)

# 回调函数 - 部门年度最高销售额
@app.callback(
    Output('department-yearly-sales', 'figure'),
    Input('year-slider', 'value')
)
def update_department_yearly_sales(selected_year):
    try:
        if df.empty:
            return go.Figure().add_annotation(text="没有数据", showarrow=False)
            
        dept_max_sales = df.groupby(['department', 'year'])['revenue'].sum().reset_index()
        dept_max_sales = dept_max_sales.loc[dept_max_sales.groupby('department')['revenue'].idxmax()]
        
        fig = go.Figure(data=[
            go.Bar(x=dept_max_sales['department'], y=dept_max_sales['revenue'],
                   text=dept_max_sales['year'].astype(str),
                   textposition='auto')
        ])
        fig.update_layout(title='各部门历史最高销售额及对应年份',
                         xaxis_title='部门',
                         yaxis_title='销售金额')
        return fig
    except Exception as e:
        print(f"部门年度销售图更新错误: {e}")
        return go.Figure().add_annotation(text="图表生成错误", showarrow=False)

if __name__ == '__main__':
    app.run(debug=True, port=8060) 