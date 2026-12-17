$(document).ready(function(){
    limitLists();
});

function limitLists() {
    var limit = 10;
    $(".relatedtags li, .series-list li").each(function(){
        if ($(this).index() >= limit) {
            $(this).addClass('hidden-list-item');
        }
    });
    $(".relatedtags ul, .series-list ul").each(function(){
        var url = $(this).parents(".dj-content").siblings("a").attr('href');
        if ($(this).children().length >= limit) {
            $(this).append("<li><a href=" + url + ">...</a></li>");
        }
    });
    
    limit = 5;
    $(".artist-list li").each(function(){
        if ($(this).index() >= limit) {
            $(this).addClass('hidden-list-item');
        }
    });
    $(".artist-list ul").each(function(){
        var url = $(this).parent().siblings("a").attr('href');
        if ($(this).children().length >= limit) {
            $(this).append("<li><a href=" + url + ">...</a></li>");
        }
    });
}