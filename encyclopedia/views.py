from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django import forms
from . import util
import markdown2
import random
from random import choice
import random as random2
import re
from django.core.validators import RegexValidator
from django.shortcuts import render, redirect


class CreateNewPage(forms.Form):
    title = forms.CharField(
        max_length = 30,        
        label = "Enter title",
        validators = [
            RegexValidator(
                regex = r'^[^*|":<>]+$',
                message = 'Please do not use any of these characters  ^  * |  "  :  <  > for the title'
            )
        ]
    )
    md_content = forms.CharField(
        label = "Please type in Mark Down Language below",
        widget = forms.Textarea(attrs = {
            'placeholder' : ""
        })
    )
    
class EditPage(forms.Form):
    # Hidden field for title
    title=forms.CharField(widget = forms.HiddenInput()),
        
    content = forms.CharField(widget=forms.Textarea,label="Content")    

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

# This function processes a query if someone types /wiki/title in the address bar.   
def entry(request, TITLE):        
    entries = util.list_entries()       
    y = [x for x in entries if x.lower() == TITLE.lower()]# Searching for the TITLE in Encyclopedia entries
    if len(y) == 1:# title exists    
        md = util.get_entry(TITLE)            
        html_content = markdown2.markdown(md)# Converting markdown to HTML 
        return render (request, "encyclopedia/entry.html",{
        "TITLE": TITLE,
        "entry": html_content,
        })        
    else:
        # title does not exist give an error message
        return render(request, "encyclopedia/error.html",{
        "message": "Requested page: is not found"
    })
        
def index(request):    
    return render(request, "encyclopedia/index.html",{
        "entries": util.list_entries()        
    })
    
# This function handles queries entered into the search box in the side bar                
def search(request):    
    title = request.GET.get('q')# Acquires title from the browser        
    title = title.strip()
    # Converts sub string into its related (full) string               
    string_list = [sub_str for sub_str in util.list_entries() if title.lower() in sub_str.lower()]             
    
    if len(string_list) == 0: # entry doesn't exit in encycopedia
        return render (request, "encyclopedia/error.html", {
            "message": "This entry doesn't exist in encyclopedia entries"
        })      
    elif len(title) == 0: # Cliked within the search box without any value
        return render(request, "encyclopedia/error.html", {
            "message": "Please enter a value in the side bar"
        })    
    elif len(string_list) >0:# One or more matches found                
        return render(request, "encyclopedia/search_results.html", {
            "string_list": string_list,
            "title": title
        })
        
# This function makes it possible to create a new page    
def NewPage(request):                
    if request.method == "POST":
        form = CreateNewPage(request.POST)
        # Create new page
        if form.is_valid():
            title = form.cleaned_data["title"]
            md_content = form.cleaned_data["md_content"]            
            if util.get_entry(title) == None:                
                util.save_entry(title, md_content)# Saves the page
                # Shows saved page
                entry = util.get_entry(title)
                md = util.get_entry(title) 
                entry = markdown2.markdown(md)# Converting markdown to html
                return render(request, "encyclopedia/creatednewpage.html", {
                    "entry": entry,
                    "title": title,
                })
               
            else:
                 # the page exists
                return render(request, "encyclopedia/error.html",{
                    "message": "This title exists. You may try another title"
                })
        # Submitted throuh post but not valid        
        return render(request, "encyclopedia/newpage.html", {
            "form": form
        })
    # Submitted through get - present an empty form    
    return render(request, "encyclopedia/newpage.html", {
        "form": CreateNewPage
    })
    
# Allows to edit a page and save the edited contents
def editpage(request, title):       
    if request.method == "GET":               
        # Check for disallowed characters present in title_check
        title_check = title
        disallowed_chars = ['^', '*', '|', '"', ':', '<', ':>']        
        y = [disallowed for disallowed in disallowed_chars if disallowed in title_check]
        if len(y) >0:
            return render(request, "encyclopedia/error.html",{
                "message": 'Please do not use any of these characters  ^  * |  "  :  <  > for the title'
            })
        if request.method == "GET":            
            TITLE = util.get_entry(title)
        if TITLE == None:
            return render(request,"encyclopedia/error.html", {
                "message": "This page doesn't exist"
            })
        # present a pre-populated form 
        return render(request, "encyclopedia/editingstage.html",{
          "form": EditPage(initial={ "content":TITLE}),
          "TITLE":title
        }) 

    if request.method == "POST":# Allow to edit the page        
            form = EditPage(request.POST)
            if form.is_valid():
                md_content = form.cleaned_data['content']
                util.save_entry(title, md_content)
                edited_md = util.get_entry(title)                  
                html_content = markdown2.markdown(edited_md)# Convert markdown to HTML content
                return render(request,"encyclopedia/editedpage.html",{
                "content":html_content,
                "title": title
                })
            # Present a blank form    
            return render(request,"encyclopedia/editingstage.html",{
            "form": editpage
            })
        
# This function produces pages at random
def randomsearch(request):
    entries = util.list_entries()
    
    TITLE = random.choice(entries)# Ramdomly search for encyclopedia entry 
    if TITLE:        
        md = util.get_entry(TITLE)
        entry = markdown2.markdown(md)# Convert markdown to HTML content
        return render(request, "encyclopedia/randompage.html",{
            "TITLE" :TITLE,
            "entry":entry,
        })
    else:
        # Highly unlikely: added for safety
        return render(request, "encyclopedia/error.html",{
            "message": "Sorry something went wrong"
        })
                    