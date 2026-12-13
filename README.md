## Move-In Packing Priority

**Data**: a list of items/boxes (label, weight, fragility, priority). Define a single “priority score” rule.

**User action**: sort items by priority score so the packing/unpacking order makes sense.

**App output**: show the ordered packing list and visualize how items move into their final positions.



#### Algorithm chosen: Merge sort

* stable (to preserve proper priority)
* not in-place (since boxes can be moved around)
* O(nlogn) lower time complexity



#### [Demo Video](https://canva.link/sdlq3r1hgxnynm7)



#### Problem Breakdown

**Decomposition:** modeling box data/properties, computing a priority score, implementing a sorting algorithm, then rendering the visuals

**Pattern Recognition:** boxes can be physically moved around, box properties are numerical

**Abstraction:** properties of the boxes are weight, fragility, and priority keeping the data strictly quantitative

**Algorithm design:**

* input: label (string), weight(float), fragility (Boolean), priority (integer)
* process:

  * compute a priority score using a formula
  * divide array until it consists of single boxes
  * compare the priority score and merge the sublists together
* output: final ordering displayed with UI and a visual representation of boxes to show how they retained their original relative placements



#### Steps to Run

Add a `requirements.txt` file in the same folder as `app.py`:

gradio

pandas



Run these commands in terminal: 

pip install -r requirements.txt

python app.py



#### [Render Link ](https://cisc121-project-gtvs.onrender.com/?)



#### Test Cases
|Label|Weight|Fragile|Priority|
|-|-|-|-|-|
|Box1|10|True|1|
|Box2|10|True|1|
|Box3|text|False|2|
|Box4|10|False|text|
||5.5|False|5|
|Box6|10.5|False|5.5|
||7.5|False||
|Box8||False||



Expected outcome:
|Label|Weight|Fragile|Priority|Score|
|-|-|-|-|-|
| Box6 | 10.5 | false | 5 | 44.8 |
| Box1 | 10 | true | 1 | 20 |
| Box2 | 10 | true | 1 | 20 |





#### Author \& Acknowledgements

Joy - built with Python



Libraries - Built with Gradio (https://gradio.app/) and Pandas (https://pandas.pydata.org/)

Deployed via Render (https://render.com/)

Google Gemini used to help Gradio, dataframe, and pandas table debugging. All code tested and reviewed by me.



