# Density-X Heroku deployment
## Test on your local.

Create a virtual environment to test the app on your local machine. If you've never created a virtual environment called 'venv' before, run:

```sh
$ conda create -n your-env-name
```

Then:

```sh
$ conda activate venv
```

Then run the thing...

```sh
$ python manage.py runserver 8000
```

Now access the local deployment at http://localhost:8000

Note if you get an error of DisallowedHost, you will need to add localhost to uploads/settings.py:

```python
ALLOWED_HOSTS = ['someapp.herokuapp.com', 'localhost']
```

## Push changes and deploy on Heroku.

NOTE: This app currently has webhooks setup so that you do not need to push to heroku. If pushed to github, Heroku app will automatically rebuild and redeploy. In other words, skip this step...

```sh
$ git add .
$ git commit -m "commit message"
$ git push heroku master
$ heroku open
```

Done forget to also push to github (here; origin master) where you should definitely also be saving these files:

```sh
$ git add .
$ git commit -m "commit message"
$ git push origin master
```

## The file structure

- The file /uploads/core/view.py is where your python code (the actual code being deployed, in this case DensityX.py) lives.
- The file /uploads/templates/base.html is the base html file that is essentially your index.html file. All other html files extend base.
- The file /uploads/core/templates/core/home.html is where the stuff on your index page is defined. For example, the upload button in DensityX is defined here.

## Some files you'll need

- urls.py - list of all the "pages" on the web interface
- view.py - where the actual python code gets called and executed. The script to run must be wrapped as a function like:

```python
def my_python_script(some_thing)
```

# python-getting-started

A barebones Python app, which can easily be deployed to Heroku.

This application supports the [Getting Started with Python on Heroku](https://devcenter.heroku.com/articles/getting-started-with-python) article - check it out.

## Authors

* **Kayla Iacovino** - [github](https://github.com/kaylai)
* **David C. Rynearson**

## License

This project is licensed under the MIT License - see the [LICENSE.md](LICENSE.md) file for details
