

document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.like-btn').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            var projectId = this.dataset.id;
            var icon = this.querySelector('i');
            
        });
    });
});