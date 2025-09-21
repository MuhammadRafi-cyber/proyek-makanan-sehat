document.getElementById('getRecipeBtn').addEventListener('click', async () => {
    const ingredients = document.getElementById('ingredientsInput').value;
    const preference = document.getElementById('preferenceSelect').value;
    
    const loading = document.getElementById('loading');
    const recipeResult = document.getElementById('resepResult');
    const errorMsg = document.getElementById('error');
    
    if (!ingredients) {
        alert("Please enter some ingredients.");
        return;
    }

    recipeResult.classList.add('hidden');
    errorMsg.classList.add('hidden');
    loading.classList.remove('hidden');

    try {
        const response = await fetch('http://127.0.0.1:5000/recommendation', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ ingredients: ingredients, preference: preference }),
        });

        const data = await response.json();
        
        if (data.success) {
            const recipe = data.recipe;
            
            document.getElementById('recipeTitle').innerText = recipe.title;
            document.getElementById('recipeDescription').innerText = recipe.description;
            
            document.getElementById('recipeImage').src = recipe.image;
            document.getElementById('recipeImage').alt = recipe.title;
            
            const populateList = (elementId, items) => {
                const list = document.getElementById(elementId);
                list.innerHTML = '';
                items.forEach(item => {
                    const li = document.createElement('li');
                    li.innerText = item;
                    list.appendChild(li);
                });
            };
            
            populateList('ingredientsList', recipe.ingredients);
            populateList('instructionsList', recipe.steps);
            
            recipeResult.classList.remove('hidden');
        } else {
            errorMsg.classList.remove('hidden');
        }
    } catch (error) {
        errorMsg.classList.remove('hidden');
        console.error('Error:', error);
    } finally {
        loading.classList.add('hidden');
    }
});