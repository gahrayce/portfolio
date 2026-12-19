# Setup the Jupyter version of Dash
from jupyter_dash import JupyterDash

# Configure the necessary Python module imports for dashboard components
import dash_leaflet as dl
from dash import dcc, html
import plotly.express as px
from dash import dash_table
from dash.dependencies import Input, Output, State
import base64
JupyterDash.infer_jupyter_proxy_config()

# Configure OS routines
import os

# Configure the plotting routines
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Import module
from CRUD_Python_Module import AnimalShelter

###########################
# Data Manipulation / Model
###########################
username = "aacuser"
password = "password123"

# Instantiate
db = AnimalShelter(username, password)

# Import data
df = pd.DataFrame.from_records(db.read({}))

## Debug
print(len(df.to_dict(orient='records')))
print(df.columns)
###########################
# Dashboard Layout / View #
###########################
app = JupyterDash(__name__)

# Image Logo Loading
image_filename = 'Grazioso Salvare Logo.png' # replace with your own image
encoded_image = base64.b64encode(open(image_filename, 'rb').read())

app.layout = html.Div([
    # I don't know what this is
    #html.Div(id='hidden-div', style={'display':'none'}),
    
    # Logo display, header
    html.A([html.Center(html.Img(src='data:image/png;base64,{}'.format(encoded_image.decode()), height = 300, width = 300))], href = 'https://www.snhu.edu', target = "_blank"),
    html.Center(html.B(html.H1('Grazioso Salvare Dashboard - Grace Wright'))),
    html.Hr(),
    html.Div(
        # Radio items for interactive selections
        dcc.RadioItems(
                id='filter-type',
                options=[
                    {'label': 'All', 'value': 'All'},
                    {'label': 'Water Rescue', 'value': 'Water'},
                    {'label': 'Mountain or Wilderness Rescue', 'value': 'Mountain'},
                    {'label': 'Disaster Rescue or Individual Tracking', 'value': 'Disaster'},
                ],
                value='All'
        )),
    html.Hr(),
    # Main data table
    dash_table.DataTable(id='datatable-id',
                         columns=[{"name": i, "id": i, "deletable": False, "selectable": True} for i in df.columns],
                         data=df.to_dict('records'),
                            editable=True,
                            row_selectable="single",
                            selected_rows=[],
                            filter_action="native",
                            sort_action="native",
                            page_action="native",
                            page_current=0,
                            page_size=10,
                        ),
    html.Br(),
    html.Hr(),
    
# Make charts adjacent
    html.Div(className='row',
         style={'display' : 'flex'},
             children=[
        html.Div(
            id='graph-id',
            className='col s12 m6',

            ),
        html.Div(
            id='map-id',
            className='col s12 m6',
            )
        ])
])

########################################
# Components / Controller Interactions #
########################################

@app.callback([Output('datatable-id','data'),
               Output('datatable-id','columns')],
              [Input('filter-type', 'value')])
# Update the dashboard
# Must work for pie chart update to work because of use of viewData
def update_dashboard(filter_type):
    query = {}
    if filter_type == 'All':
        query = {}
    elif filter_type == 'Water':
        query = {"animal_type": "Dog", "breed": {"$in": ["Labrador Retriever", "Newfoundland"]}}
    elif filter_type == 'Mountain':
        query = {"animal_type": "Dog", "breed": {"$in": ["German Shepherd", "Alaskan Malamute", "Old English Sheepdog", "Siberian Husky", "Rottweiler"]}}
    elif filter_type == 'Disaster':
        query = {"animal_type": "Dog", "breed": {"$in": ["Doberman Pinscher", "German Shepherd", "Golden Retriever", "Bloodhound", "Rottweiler"]}}
    
    df = pd.DataFrame.from_records(db.read(query)) # updates df
    columns = [{"name": i, "id": i, "deletable": False, "selectable": True} for i in df.columns]
    data = df.to_dict('records') # assigns updated df to records
    return (data,columns)

# Pie chart population and update
@app.callback(
    Output('graph-id', "children"),
    [Input('datatable-id', "derived_virtual_data")])
def update_graphs(viewData):
    dff = pd.DataFrame.from_dict(viewData)
    return [
        dcc.Graph(            
            figure = px.pie(dff, names='breed', title='Preferred Animals')
        )    
    ]

# Highlights cell on data table when selected
@app.callback(
    Output('datatable-id', 'style_data_conditional'),
    [Input('datatable-id', 'selected_columns')]
)
def update_styles(selected_columns):
    return [{
        'if': { 'column_id': i },
        'background_color': '#D2F3FF'
    } for i in selected_columns]

# This callback will update the geo-location chart for the selected data entry
# derived_virtual_data: set of data available from the table (dictionary)
# derived_virtual_selected_rows: the selected row(s) in the table (list)
@app.callback(
    Output('map-id', "children"),    
    [Input('datatable-id', "derived_virtual_selected_rows")])
def update_map(virtualRows):
    
    print(virtualRows)
    
    # View creation
    if not virtualRows:
        markerArray = (30.75,-97.48)
        toolTip = "Austin Animal Center"
        popUpHeading = "Austin Animal Center"
        popUpParagraph = "Located at 30.75, -97.48"
        
    else: # Build the context based on the selection
        dff = pd.DataFrame(df.iloc[virtualRows])
        coordLat = float(dff['location_lat'].to_string().split()[1])
        coordLong = float(dff['location_long'].to_string().split()[1])
        markerArray = (coordLat, coordLong)
        
        toolTip = dff['breed']
        popUpHeading = dff['name']
        popUpParagraph = dff['sex_upon_outcome']
        
    # Return a map using data from selected row
    return [
        dl.Map(style={'width': '600px', 'height': '300px'}, center=[30.75,-97.48],
                   zoom=10, children=[dl.TileLayer(id="base-layer-id"),
                                      dl.Marker(position=markerArray, children=[
                                          dl.Tooltip(toolTip),
                                          dl.Popup([
                                              html.H1(popUpHeading),
                                              html.P(popUpParagraph)])
                                      ])
                    ])
    ]      

# Run app and display result in jupyterlab mode, note, if you have previously run a prior app, the default port of 8050 may not be available, if so, try setting an alternate port.
app.run_server() 

