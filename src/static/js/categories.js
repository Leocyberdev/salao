function loadCategories() {
    $("#categoriesTableBody").html(
        `<tr><td colspan="2" class="text-center py-4"><i class="fas fa-spinner fa-spin me-2"></i>Carregando...</td></tr>`
    );

    makeRequest("/api/merchant/categories")
        .done(function (response) {
            let html = "";

            if (response.categories.length === 0) {
                html = `<tr><td colspan="2" class="text-center py-4">Nenhuma categoria cadastrada</td></tr>`;
            } else {
                response.categories.forEach(function (category) {
                    html += `
                        <tr>
                            <td>${category.name}</td>
                            <td>
                                <div class="btn-group btn-group-sm">
                                    <button class="btn btn-info" onclick="editCategory(${category.id}, '${category.name}')" title="Editar">
                                        <i class="fas fa-edit"></i>
                                    </button>
                                    <button class="btn btn-danger" onclick="deleteCategory(${category.id})" title="Excluir">
                                        <i class="fas fa-trash"></i>
                                    </button>
                                </div>
                            </td>
                        </tr>
                    `;
                });
            }

            $("#categoriesTableBody").html(html);
        })
        .fail(function (xhr) {
            $("#categoriesTableBody").html(
                `<tr><td colspan="2" class="text-center py-4 text-danger">Erro ao carregar categorias</td></tr>`
            );
        });
}

// Função para adicionar categoria


// Função para preencher modal de edição
function editCategory(id, name) {
    $("#editCategoryId").val(id);
    $("#editCategoryName").val(name);
    $("#editCategoryModal").modal("show");
}

// Função para atualizar categoria
$("#updateCategoryBtn").on("click", function () {
    const id = $("#editCategoryId").val();
    const name = $("#editCategoryName").val();

    if (!name) {
        showAlert("Nome da categoria é obrigatório", "danger");
        return;
    }

    makeRequest(`/api/merchant/categories/${id}`, "PUT", { name: name })
        .done(function (response) {
            showAlert(response.message, "success");
            $("#editCategoryModal").modal("hide");

        })
        .fail(function (xhr) {
            showAlert(xhr.responseJSON.error, "danger");
        });
});

// Função para excluir categoria
function deleteCategory(id) {
    if (!confirm("Tem certeza que deseja excluir esta categoria? Isso não poderá ser desfeito se houver serviços associados.")) {
        return;
    }

    makeRequest(`/api/merchant/categories/${id}`, "DELETE")
        .done(function (response) {
            showAlert(response.message, "success");

        })
        .fail(function (xhr) {
            showAlert(xhr.responseJSON.error, "danger");
        });
}

// Chamar loadCategories quando a seção de categorias for ativad

// Atualizar o dropdown de categorias no modal de adicionar serviço
$(document).on("show.bs.modal", "#addServiceModal", function () {
    makeRequest("/api/merchant/categories")
        .done(function (response) {
            let options = "<option value=''>Selecione uma Categoria</option>";
            response.categories.forEach(function (category) {
                options += `<option value="${category.name}">${category.name}</option>`;
            });
            $("#serviceCategory").html(options);
        })
        .fail(function (xhr) {
            showAlert("Erro ao carregar categorias para serviços", "danger");
        });
});

// Atualizar o dropdown de categorias no modal de editar serviço
$(document).on("show.bs.modal", "#editServiceModal", function () {
    const currentCategory = $("#editServiceCategory").data("current-category"); // Armazenar a categoria atual em um atributo data
    makeRequest("/api/merchant/categories")
        .done(function (response) {
            let options = "<option value=''>Selecione uma Categoria</option>";
            response.categories.forEach(function (category) {
                options += `<option value="${category.name}"${category.name === currentCategory ? ' selected' : ''}>${category.name}</option>`;
            });
            $("#editServiceCategory").html(options);
        })
        .fail(function (xhr) {
            showAlert("Erro ao carregar categorias para serviços", "danger");
        });
});



$(document).ready(function() {
    // Lógica para adicionar categoria
    $("#addCategoryForm").submit(function(event) {
        event.preventDefault();
        var categoryName = $("#categoryName").val();

        $.ajax({
            url: "/api/merchant/categories",
            type: "POST",
            contentType: "application/json",
            data: JSON.stringify({ name: categoryName }),
            success: function(response) {
                showAlert(response.message, "success");
                $("#addCategoryModal").modal("hide");
                $("#addCategoryForm")[0].reset();
                // Adicionar a nova categoria à tabela dinamicamente
                var newRow = `
                    <tr>
                        <td>${response.category.name}</td>
                        <td>
                            <button class="btn btn-sm btn-info edit-category-btn" data-id="${response.category.id}" data-name="${response.category.name}">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-danger delete-category-btn" data-id="${response.category.id}">
                                <i class="fas fa-trash"></i>
                            </button>
                        </td>
                    </tr>
                `;
                $("#categoriesTableBody").append(newRow);
            },
            error: function(xhr) {
                showAlert(xhr.responseJSON.error, "danger");
            }
        });
    });
});


