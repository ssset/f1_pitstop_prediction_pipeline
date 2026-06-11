import click

from src.config import Settings
from src.exceptions.database import F1StrategyException
from src.ioc import container
from src.pipeline.model_pipeline import F1ModelPipeline


@click.command()
def main():
    """Точка входа пайплайна прогнозированния стратегии пит-стопа в Формуле 1."""
    click.echo('Запуск ML-пайплайна...')

    try:
        pipeline = container.resolve(F1ModelPipeline)
        settings = container.resolve(Settings)
        click.echo('Запуск обучения модели...')
        pipeline.run_training()

        click.echo('Расчет вероятностей пит-стопов.')
        submit = pipeline.run_inference()
        output = settings.PREDICTIONS_OUTPUT_PATH
        submit.to_csv(output, index=False)
        click.echo(f'Сабмит сохранен в {output}')

    except F1StrategyException as e:
        click.echo(f'Критическая ошибка в ходе выполнения пайплайна: {e}')
    except Exception as e:
        click.echo(f'Непредвиденная критическая ошибка {e}')

if __name__ == '__main__':
    main()