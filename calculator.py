import operator
import os
import sqlite3
from contextlib import closing
from pathlib import Path

import click


OPERATIONS = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv,
    '^': operator.pow,
    '%': operator.mod,
}
DB_PATH = Path(os.getenv('HISTORY_DB', '/data/history.sqlite3'))


@click.command()
@click.option('--history', is_flag=True, help='Показать историю вычислений.')
def calculator(history):
    """Консольный калькулятор с сохранением истории вычислений в Docker томе."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, expression TEXT NOT NULL)')
        if history:
            rows = db.execute('SELECT id, expression FROM history ORDER BY id').fetchall()
            if not rows:
                click.echo('История вычислений пуста.')
                return
            for row_id, expression in rows:
                click.echo(f'[{row_id}] {expression}')
            return

        first = click.prompt('Первое число', type=float)
        symbol = click.prompt('Операция (+, -, *, /, ^, %)', type=click.Choice(list(OPERATIONS)))
        second = click.prompt('Второе число', type=float)
        if symbol in ('/', '%') and second == 0:
            raise click.ClickException('Ошибка: Деление на ноль.')

        result = OPERATIONS[symbol](first, second)
        expression = f'{first:g} {symbol} {second:g} = {result:g}'
        db.execute('INSERT INTO history (expression) VALUES (?)', (expression,))
        click.echo(expression)


if __name__ == '__main__':
    calculator()
