$(document).ready(function(){
    $('.text').textillate({
        loop: true,
        sync: true,
        in: {
            effect: "bounceIn",
        },
        out: {
            effect: "bounceOut",
        }
    })

    function appendMessage(who, message) {
        var row = $('<div class="chat-message"></div>');
        row.append($('<strong></strong>').text(who + ': '));
        row.append($('<span></span>').text(message));
        $('#chatHistory').append(row);
        $('#chatHistory').scrollTop($('#chatHistory')[0].scrollHeight);

        var panel = bootstrap.Offcanvas.getOrCreateInstance(document.getElementById('offcanvasScrolling'));
        panel.show();
    }

    $('#chatBox').on('keypress', function(e){
        if (e.which !== 13) return;
        var text = $(this).val().trim();
        if (!text) return;
        $(this).val('');
        appendMessage('You', text);
        eel.send_text_command(text)(function(response){
            appendMessage('Darvis', response);
        });
    });

    $('#micBtn').on('click', function(){
        var btn = $(this);
        btn.addClass('listening');
        eel.start_voice_capture()(function(result){
            btn.removeClass('listening');
            if (result.heard) {
                appendMessage('You', result.heard);
            }
            appendMessage('Darvis', result.response);
        });
    });
})
